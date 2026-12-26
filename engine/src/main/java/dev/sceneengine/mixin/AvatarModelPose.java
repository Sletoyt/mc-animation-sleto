package dev.sceneengine.mixin;

import dev.sceneengine.LimbPoseBridge;
import net.minecraft.client.model.player.PlayerModel;
import net.minecraft.client.renderer.entity.state.AvatarRenderState;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * Applies movie-style keyframe limb & body poses after Minecraft computes default avatar animations.
 * Made by sleto (mc-animation-sleto).
 */
@Mixin(PlayerModel.class)
public abstract class AvatarModelPose {
	@Inject(method = "setupAnim(Lnet/minecraft/client/renderer/entity/state/AvatarRenderState;)V", at = @At("TAIL"))
	private void sleto$applyLimbPose(AvatarRenderState state, CallbackInfo ci) {
		LimbPoseBridge.apply((PlayerModel) (Object) this, state);
	}
}
