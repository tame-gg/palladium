package org.purpurmc.purpur;

import com.destroystokyo.paper.util.VersionFetcher;
import net.kyori.adventure.text.Component;

// PaperServerInternalAPIBridge instantiates this class directly.
public final class PurpurVersionFetcher implements VersionFetcher {
    @Override
    public long getCacheTime() {
        return 720000L;
    }

    @Override
    public Component getVersionMessage() {
        return Component.text("Palladium experimental for Minecraft 26.4.1, based on Purpur 2670. https://github.com/tame-gg/palladium");
    }
}
