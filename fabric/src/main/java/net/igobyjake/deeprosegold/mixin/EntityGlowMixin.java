package net.igobyjake.deeprosegold.mixin;

import net.igobyjake.deeprosegold.client.Echolocation;
import net.minecraft.world.entity.Entity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * Client only (listed under "client" in the mixins file): draws the echolocation outlines.
 * Glowing uses vanilla's outline; its colour normally comes from the entity's team colour.
 * Only on the client's copy of entities, so other players and the server never see it.
 */
@Mixin(Entity.class)
public abstract class EntityGlowMixin {
    @Inject(method = "isCurrentlyGlowing", at = @At("RETURN"), cancellable = true)
    private void deeprosegold$echoGlow(CallbackInfoReturnable<Boolean> cir) {
        Entity self = (Entity) (Object) this;
        if (!cir.getReturnValueZ() && self.level().isClientSide() && Echolocation.glowColor(self) >= 0) cir.setReturnValue(true);
    }

    @Inject(method = "getTeamColor", at = @At("HEAD"), cancellable = true)
    private void deeprosegold$echoColor(CallbackInfoReturnable<Integer> cir) {
        Entity self = (Entity) (Object) this;
        if (!self.level().isClientSide()) return;
        int color = Echolocation.glowColor(self);
        if (color >= 0) cir.setReturnValue(color);
    }
}
