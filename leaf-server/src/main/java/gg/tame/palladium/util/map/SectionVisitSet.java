// Based on the Leaf Optimize PoiAccess visited section tracking patch by HaHaWTH and MrlingXD.
// GPL-3.0-only; see the accompanying patch header for the original attribution.
package gg.tame.palladium.util.map;

import java.util.HashSet;
import java.util.Set;

public final class SectionVisitSet {
    private static final long MAX_DENSE_SECTIONS = 8L * 1024 * 1024;
    private final int minX;
    private final int minY;
    private final int minZ;
    private final int maxX;
    private final int maxY;
    private final int maxZ;
    private final long sizeX;
    private final long sizeY;
    private final long[] bits;
    private final Set<Section> sparse;

    public SectionVisitSet(int minX, int minY, int minZ, int maxX, int maxY, int maxZ) {
        if (maxX < minX || maxY < minY || maxZ < minZ) {
            throw new IllegalArgumentException("Invalid section bounds");
        }
        this.minX = minX;
        this.minY = minY;
        this.minZ = minZ;
        this.maxX = maxX;
        this.maxY = maxY;
        this.maxZ = maxZ;
        this.sizeX = (long) maxX - minX + 1;
        this.sizeY = (long) maxY - minY + 1;
        final long sizeZ = (long) maxZ - minZ + 1;
        final boolean dense = this.sizeX <= MAX_DENSE_SECTIONS / this.sizeY
            && this.sizeX * this.sizeY <= MAX_DENSE_SECTIONS / sizeZ;
        this.bits = dense ? new long[(int) ((this.sizeX * this.sizeY * sizeZ + 63) >>> 6)] : new long[0];
        this.sparse = dense ? Set.of() : new HashSet<>();
    }

    public boolean mark(int x, int y, int z) {
        if (x < this.minX || x > this.maxX || y < this.minY || y > this.maxY || z < this.minZ || z > this.maxZ) {
            return false;
        }
        if (this.bits.length == 0) {
            return this.sparse.add(new Section(x, y, z));
        }
        final int index = (int) ((((long) z - this.minZ) * this.sizeX + ((long) x - this.minX)) * this.sizeY + ((long) y - this.minY));
        final int wordIndex = index >>> 6;
        final long mask = 1L << (index & 63);
        final long previous = this.bits[wordIndex];
        this.bits[wordIndex] = previous | mask;
        return (previous & mask) == 0;
    }

    private record Section(int x, int y, int z) {}
}
