package com.saadshafi.enterpriseai.fashion.domain.experiment;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.List;

/**
 * Deterministic A/B assignment: hashing (experiment, user) gives every user a sticky arm with
 * no stored state, and the split follows the configured weights.
 */
public final class ExperimentAssigner {

    public record Arm(String name, int weight) {
        public Arm {
            if (name == null || name.isBlank() || weight <= 0) {
                throw new IllegalArgumentException("arm needs a name and a positive weight");
            }
        }
    }

    private final List<Arm> arms;
    private final int totalWeight;

    public ExperimentAssigner(List<Arm> arms) {
        if (arms == null || arms.isEmpty()) {
            throw new IllegalArgumentException("at least one arm is required");
        }
        this.arms = List.copyOf(arms);
        this.totalWeight = arms.stream().mapToInt(Arm::weight).sum();
    }

    public String assign(String experiment, String userId) {
        int bucket = Math.floorMod(hash(experiment + ":" + userId), totalWeight);
        int cumulative = 0;
        for (Arm arm : arms) {
            cumulative += arm.weight();
            if (bucket < cumulative) {
                return arm.name();
            }
        }
        throw new IllegalStateException("unreachable");
    }

    static int hash(String key) {
        try {
            byte[] d = MessageDigest.getInstance("SHA-256").digest(key.getBytes(StandardCharsets.UTF_8));
            return ((d[0] & 0xff) << 24) | ((d[1] & 0xff) << 16) | ((d[2] & 0xff) << 8) | (d[3] & 0xff);
        } catch (NoSuchAlgorithmException e) {
            throw new IllegalStateException(e);
        }
    }
}
