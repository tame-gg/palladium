package gg.tame.palladium.util.map;

import org.junit.jupiter.api.Test;

import java.util.HashSet;
import java.util.Random;
import java.util.Set;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

class SectionVisitSetTest {
    @Test
    void coversDenseAndSparseBounds() {
        SectionVisitSetHarness.main(new String[0]);
        assertThrows(IllegalArgumentException.class, () -> new SectionVisitSet(2, 0, 0, 1, 1, 1));
    }

    @Test
    void matchesReferenceForNonCubicVolume() {
        record Section(int x, int y, int z) {}
        Set<Section> visited = new HashSet<>();
        SectionVisitSet actual = new SectionVisitSet(-11, -4, 2, 5, 19, 10);
        Random random = new Random(42);
        for (int i = 0; i < 30000; i++) {
            int x = random.nextInt(-12, 7);
            int y = random.nextInt(-5, 21);
            int z = random.nextInt(1, 12);
            boolean inside = x >= -11 && x <= 5 && y >= -4 && y <= 19 && z >= 2 && z <= 10;
            assertEquals(inside && visited.add(new Section(x, y, z)), actual.mark(x, y, z));
        }
    }
}
