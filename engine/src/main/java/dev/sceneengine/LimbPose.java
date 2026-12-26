package dev.sceneengine;

import com.google.gson.GsonBuilder;
import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import net.minecraft.client.Minecraft;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.model.player.PlayerModel;
import net.minecraft.client.renderer.entity.state.AvatarRenderState;

import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;

/**
 * Movie-style 3D keyframe limb and body pose animator for Minecraft characters (player + mannequins).
 *
 * Plan JSON schema:
 *   "poses": [
 *     {
 *       "actor": "player",                 // "player" or mannequin id from "people" (e.g. "dost")
 *       "breathe": true,                   // subtle chest/arm idle motion so characters feel alive
 *       "keys": [
 *         {"t": 0,  "weight": 0, "ease": "easeInOut"},
 *         {"t": 15, "weight": 1, "ease": "easeOut",
 *          "rightArm": [-110, 15, 10],     // degrees [pitch, yaw, roll]
 *          "leftArm":  [-20, 0, -8],
 *          "head":     [-8, 12, 5],
 *          "body":     [6, 0, 0]}
 *       ]
 *     }
 *   ]
 *
 * During recording, `t` is scene tick (mapped to replay tick when writing poses.json).
 * During Flashback replay export, poses.json is loaded and sampled using exact sub-tick replay time
 * (`FlashbackBridge.currentReplayTick()`), so limb motion stays butter-smooth at 30/60 fps and slow-mo.
 *
 * Made by sleto (mc-animation-sleto, forked from Scene Engine).
 */
final class LimbPose {
	static final class Bone {
		final float x, y, z;
		Bone(float x, float y, float z) { this.x = x; this.y = y; this.z = z; }
		static Bone zero() { return new Bone(0, 0, 0); }
		static Bone lerp(Bone a, Bone b, float u) {
			return new Bone(a.x + (b.x - a.x) * u, a.y + (b.y - a.y) * u, a.z + (b.z - a.z) * u);
		}
		JsonArray toJson() {
			JsonArray arr = new JsonArray();
			arr.add(x); arr.add(y); arr.add(z);
			return arr;
		}
		static Bone fromJson(JsonElement el) {
			if (el == null || !el.isJsonArray()) return null;
			JsonArray a = el.getAsJsonArray();
			return new Bone(
				a.size() > 0 ? a.get(0).getAsFloat() : 0f,
				a.size() > 1 ? a.get(1).getAsFloat() : 0f,
				a.size() > 2 ? a.get(2).getAsFloat() : 0f
			);
		}
	}

	static final class PoseKey {
		double t;           // scene tick in plan JSON, or replay tick in poses.json
		float weight = 1f;  // 0 = pure vanilla anim, 1 = full movie pose
		boolean additive = false;
		String ease = "easeInOut";
		Bone head, body, rightArm, leftArm, rightLeg, leftLeg, bodyOffset;

		JsonObject toJson(double tickOverride) {
			JsonObject o = new JsonObject();
			o.addProperty("t", tickOverride);
			o.addProperty("weight", weight);
			if (additive) o.addProperty("additive", true);
			o.addProperty("ease", ease);
			if (head != null) o.add("head", head.toJson());
			if (body != null) o.add("body", body.toJson());
			if (rightArm != null) o.add("rightArm", rightArm.toJson());
			if (leftArm != null) o.add("leftArm", leftArm.toJson());
			if (rightLeg != null) o.add("rightLeg", rightLeg.toJson());
			if (leftLeg != null) o.add("leftLeg", leftLeg.toJson());
			if (bodyOffset != null) o.add("bodyOffset", bodyOffset.toJson());
			return o;
		}

		static PoseKey fromJson(JsonObject o) {
			PoseKey k = new PoseKey();
			k.t = o.has("t") ? o.get("t").getAsDouble() : 0.0;
			k.weight = o.has("weight") ? o.get("weight").getAsFloat() : 1f;
			k.additive = o.has("additive") && o.get("additive").getAsBoolean();
			k.ease = o.has("ease") ? o.get("ease").getAsString() : "easeInOut";
			k.head = Bone.fromJson(o.get("head"));
			k.body = Bone.fromJson(o.get("body"));
			k.rightArm = Bone.fromJson(o.get("rightArm"));
			k.leftArm = Bone.fromJson(o.get("leftArm"));
			k.rightLeg = Bone.fromJson(o.get("rightLeg"));
			k.leftLeg = Bone.fromJson(o.get("leftLeg"));
			k.bodyOffset = Bone.fromJson(o.get("bodyOffset"));
			return k;
		}
	}

	static final class Track {
		String actor = "player";
		boolean breathe = true;
		final List<PoseKey> keys = new ArrayList<>();

		void sort() { keys.sort(Comparator.comparingDouble(k -> k.t)); }
	}

	private static final Map<String, Track> TRACKS = new LinkedHashMap<>();
	private static volatile boolean replayMode = false;

	private static final float DEG_TO_RAD = (float) (Math.PI / 180.0);

	static synchronized void reset() {
		TRACKS.clear();
		replayMode = false;
	}

	static synchronized void loadFromPlan(List<Track> planTracks) {
		TRACKS.clear();
		replayMode = false;
		if (planTracks == null) return;
		for (Track tr : planTracks) {
			tr.sort();
			TRACKS.put(tr.actor.toLowerCase(Locale.ROOT), tr);
		}
	}

	static List<Track> parseTracks(JsonArray arr) {
		List<Track> list = new ArrayList<>();
		if (arr == null) return list;
		for (JsonElement el : arr) {
			if (!el.isJsonObject()) continue;
			JsonObject o = el.getAsJsonObject();
			Track tr = new Track();
			tr.actor = o.has("actor") ? o.get("actor").getAsString() : "player";
			tr.breathe = !o.has("breathe") || o.get("breathe").getAsBoolean();
			if (o.has("keys") && o.get("keys").isJsonArray()) {
				for (JsonElement ke : o.getAsJsonArray("keys")) {
					if (ke.isJsonObject()) tr.keys.add(PoseKey.fromJson(ke.getAsJsonObject()));
				}
			}
			tr.sort();
			if (!tr.keys.isEmpty()) list.add(tr);
		}
		return list;
	}

	static synchronized boolean hasAny() {
		return !TRACKS.isEmpty();
	}

	/** Load replay-tick-aligned poses.json for Flashback export. */
	static synchronized void loadReplayPoses(Path file) {
		TRACKS.clear();
		replayMode = true;
		if (file == null || !Files.exists(file)) return;
		try {
			JsonElement root = JsonParser.parseString(Files.readString(file));
			JsonArray arr = root.isJsonArray() ? root.getAsJsonArray()
				: (root.isJsonObject() && root.getAsJsonObject().has("poses") ? root.getAsJsonObject().getAsJsonArray("poses") : null);
			for (Track tr : parseTracks(arr)) {
				TRACKS.put(tr.actor.toLowerCase(Locale.ROOT), tr);
			}
			SceneEngine.LOG.info("SceneEngine: loaded {} limb pose track(s) from {}", TRACKS.size(), file);
		} catch (Exception e) {
			SceneEngine.LOG.warn("SceneEngine: failed to load poses from {}: {}", file, e.toString());
		}
	}

	/** Save replay-tick-aligned poses.json after recording completes. */
	static synchronized void saveReplayPoses(Path outDir, List<Track> planTracks, JsonArray playerRows, int lead) {
		if (planTracks == null || planTracks.isEmpty()) return;
		try {
			Files.createDirectories(outDir);
			JsonArray arr = new JsonArray();
			for (Track tr : planTracks) {
				JsonObject to = new JsonObject();
				to.addProperty("actor", tr.actor);
				to.addProperty("breathe", tr.breathe);
				JsonArray ks = new JsonArray();
				for (PoseKey k : tr.keys) {
					double recTick = playerRows != null && !playerRows.isEmpty()
						? Exporter.recSmooth(playerRows, (int) Math.round(k.t)) + (k.t - Math.round(k.t))
						: k.t + lead;
					ks.add(k.toJson(recTick));
				}
				to.add("keys", ks);
				arr.add(to);
			}
			Path dest = outDir.resolve("poses.json");
			Files.writeString(dest, new GsonBuilder().setPrettyPrinting().create().toJson(arr));
			SceneEngine.LOG.info("SceneEngine: wrote {} pose track(s) to {}", planTracks.size(), dest);
		} catch (Exception e) {
			SceneEngine.LOG.warn("SceneEngine: failed to save poses.json: {}", e.toString());
		}
	}

	private static float ease(String kind, float u) {
		u = Math.max(0f, Math.min(1f, u));
		return switch (kind == null ? "easeInOut" : kind) {
			case "linear" -> u;
			case "step" -> u >= 1f ? 1f : 0f;
			case "easeIn" -> u * u * u;
			case "easeOut" -> { float v = 1f - u; yield 1f - v * v * v; }
			case "back" -> {
				float c1 = 1.70158f, c3 = c1 + 1f, v = u - 1f;
				yield 1f + c3 * v * v * v + c1 * v * v;
			}
			default -> u < 0.5f ? 4f * u * u * u : 1f - (float) Math.pow(-2f * u + 2f, 3) / 2f;
		};
	}

	private static double currentTimeTicks() {
		if (replayMode && Director.flashback) {
			double rt = FlashbackBridge.currentReplayTick();
			if (rt >= 0) return rt;
		}
		return Director.serverT >= 0 ? Director.serverT : -1;
	}

	/** Resolve actor key ("player" or mannequin id) from the rendered skin texture path. */
	private static String resolveActorKey(AvatarRenderState state) {
		if (state == null || state.skin == null || state.skin.body() == null || state.skin.body().id() == null) {
			return "player";
		}
		String path = state.skin.body().id().getPath();
		int idx = path.indexOf("entity/people/");
		if (idx >= 0) {
			String tail = path.substring(idx + "entity/people/".length());
			if (tail.endsWith(".png")) tail = tail.substring(0, tail.length() - 4);
			return tail.toLowerCase(Locale.ROOT);
		}
		// Match local player skin / default offline skin names as "player"
		if (Minecraft.getInstance().player != null && state.id == Minecraft.getInstance().player.getId()) {
			return "player";
		}
		return "player";
	}

	/** Called at the tail of PlayerModel.setupAnim(AvatarRenderState). */
	static void apply(PlayerModel model, AvatarRenderState state) {
		if (TRACKS.isEmpty()) return;
		double now = currentTimeTicks();
		if (now < 0) return;

		Track tr;
		synchronized (LimbPose.class) {
			String key = resolveActorKey(state);
			tr = TRACKS.get(key);
			if (tr == null || tr.keys.isEmpty()) return;
		}

		// Find bracketing keyframes
		PoseKey a = tr.keys.get(0);
		PoseKey b = tr.keys.get(tr.keys.size() - 1);
		if (now <= a.t) {
			b = a;
		} else if (now >= b.t) {
			a = b;
		} else {
			for (int i = 0; i < tr.keys.size() - 1; i++) {
				PoseKey k0 = tr.keys.get(i);
				PoseKey k1 = tr.keys.get(i + 1);
				if (now >= k0.t && now <= k1.t) { a = k0; b = k1; break; }
			}
		}

		float rawU = (b.t <= a.t) ? 1f : (float) ((now - a.t) / (b.t - a.t));
		float u = ease(b.ease, rawU);
		float w = Math.max(0f, Math.min(1f, a.weight + (b.weight - a.weight) * u));
		if (w <= 0.001f) return;

		boolean additive = b.additive || a.additive;
		float breathePhase = (float) (now * 0.14);
		float breatheArm = tr.breathe ? (float) Math.sin(breathePhase) * 0.035f : 0f;
		float breatheHead = tr.breathe ? (float) Math.sin(breathePhase * 0.8 + 0.5) * 0.02f : 0f;

		applyPart(model.head, a.head, b.head, u, w, additive, breatheHead, 0f, 0f);
		applyPart(model.body, a.body, b.body, u, w, additive, 0f, 0f, 0f);
		applyPart(model.rightArm, a.rightArm, b.rightArm, u, w, additive, breatheArm, 0f, breatheArm * 0.6f);
		applyPart(model.leftArm, a.leftArm, b.leftArm, u, w, additive, -breatheArm, 0f, -breatheArm * 0.6f);
		applyPart(model.rightLeg, a.rightLeg, b.rightLeg, u, w, additive, 0f, 0f, 0f);
		applyPart(model.leftLeg, a.leftLeg, b.leftLeg, u, w, additive, 0f, 0f, 0f);

		if (a.bodyOffset != null || b.bodyOffset != null) {
			Bone boA = a.bodyOffset != null ? a.bodyOffset : Bone.zero();
			Bone boB = b.bodyOffset != null ? b.bodyOffset : Bone.zero();
			Bone bo = Bone.lerp(boA, boB, u);
			model.head.x += bo.x * w; model.head.y += bo.y * w; model.head.z += bo.z * w;
			model.body.x += bo.x * w; model.body.y += bo.y * w; model.body.z += bo.z * w;
			model.rightArm.x += bo.x * w; model.rightArm.y += bo.y * w; model.rightArm.z += bo.z * w;
			model.leftArm.x += bo.x * w; model.leftArm.y += bo.y * w; model.leftArm.z += bo.z * w;
			model.rightLeg.x += bo.x * w; model.rightLeg.y += bo.y * w; model.rightLeg.z += bo.z * w;
			model.leftLeg.x += bo.x * w; model.leftLeg.y += bo.y * w; model.leftLeg.z += bo.z * w;
		}

		// Keep outer skin layers locked to base limbs
		syncLayer(model.hat, model.head);
		syncLayer(model.jacket, model.body);
		syncLayer(model.rightSleeve, model.rightArm);
		syncLayer(model.leftSleeve, model.leftArm);
		syncLayer(model.rightPants, model.rightLeg);
		syncLayer(model.leftPants, model.leftLeg);
	}

	private static void applyPart(ModelPart part, Bone a, Bone b, float u, float w, boolean additive,
								  float addX, float addY, float addZ) {
		if (a == null && b == null) return;
		Bone ba = a != null ? a : Bone.zero();
		Bone bb = b != null ? b : Bone.zero();
		float tx = (ba.x + (bb.x - ba.x) * u) * DEG_TO_RAD + addX;
		float ty = (ba.y + (bb.y - ba.y) * u) * DEG_TO_RAD + addY;
		float tz = (ba.z + (bb.z - ba.z) * u) * DEG_TO_RAD + addZ;
		if (additive) {
			part.xRot += tx * w;
			part.yRot += ty * w;
			part.zRot += tz * w;
		} else {
			part.xRot = part.xRot + (tx - part.xRot) * w;
			part.yRot = part.yRot + (ty - part.yRot) * w;
			part.zRot = part.zRot + (tz - part.zRot) * w;
		}
	}

	private static void syncLayer(ModelPart layer, ModelPart base) {
		if (layer == null || base == null) return;
		layer.x = base.x; layer.y = base.y; layer.z = base.z;
		layer.xRot = base.xRot; layer.yRot = base.yRot; layer.zRot = base.zRot;
	}
}
