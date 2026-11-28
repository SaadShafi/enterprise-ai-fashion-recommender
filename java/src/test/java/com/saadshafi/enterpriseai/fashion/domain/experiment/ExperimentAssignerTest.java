package com.saadshafi.enterpriseai.fashion.domain.experiment;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

import java.util.List;
import org.junit.jupiter.api.Test;

class ExperimentAssignerTest {

    private final ExperimentAssigner assigner = new ExperimentAssigner(List.of(
            new ExperimentAssigner.Arm("A", 50), new ExperimentAssigner.Arm("B", 50)));

    @Test
    void assignmentIsSticky() {
        assertThat(assigner.assign("exp", "user-1")).isEqualTo(assigner.assign("exp", "user-1"));
    }

    @Test
    void splitIsRoughlyBalanced() {
        long a = java.util.stream.IntStream.range(0, 10_000)
                .filter(i -> assigner.assign("exp", "u" + i).equals("A")).count();
        assertThat(a).isBetween(4_700L, 5_300L);
    }

    @Test
    void validatesArms() {
        assertThatThrownBy(() -> new ExperimentAssigner(List.of())).isInstanceOf(IllegalArgumentException.class);
        assertThatThrownBy(() -> new ExperimentAssigner.Arm("x", 0)).isInstanceOf(IllegalArgumentException.class);
    }
}
