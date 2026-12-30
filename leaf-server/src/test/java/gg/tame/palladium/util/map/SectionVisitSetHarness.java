package gg.tame.palladium.util.map;

public final class SectionVisitSetHarness {
    public static void main(String[] args) {
        SectionVisitSet dense = new SectionVisitSet(-3, -2, -5, 4, 5, 2);
        for (int x = -3; x <= 4; x++) {
            for (int y = -2; y <= 5; y++) {
                for (int z = -5; z <= 2; z++) {
                    require(dense.mark(x, y, z));
                    require(!dense.mark(x, y, z));
                }
            }
        }
        require(!dense.mark(-4, 0, 0));
        require(!dense.mark(0, 6, 0));
        SectionVisitSet sparse = new SectionVisitSet(Integer.MIN_VALUE, -64, Integer.MIN_VALUE, Integer.MAX_VALUE, 64, Integer.MAX_VALUE);
        require(sparse.mark(Integer.MIN_VALUE, -64, Integer.MIN_VALUE));
        require(sparse.mark(Integer.MAX_VALUE, 64, Integer.MAX_VALUE));
        require(!sparse.mark(Integer.MIN_VALUE, -64, Integer.MIN_VALUE));
        require(!sparse.mark(0, 65, 0));
    }

    private static void require(boolean result) {
        if (!result) throw new AssertionError("Section visitation mismatch");
    }
}
