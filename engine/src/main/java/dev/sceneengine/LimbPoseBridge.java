package dev.sceneengine;

import net.minecraft.client.model.player.PlayerModel;
import net.minecraft.client.renderer.entity.state.AvatarRenderState;

/** Public bridge so the client mixin package can invoke package-private LimbPose cleanly. */
public final class LimbPoseBridge {
	private LimbPoseBridge() {}
	public static void apply(PlayerModel model, AvatarRenderState state) {
		LimbPose.apply(model, state);
	}
}
