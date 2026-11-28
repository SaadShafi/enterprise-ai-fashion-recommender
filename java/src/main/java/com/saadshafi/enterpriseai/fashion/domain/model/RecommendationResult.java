package com.saadshafi.enterpriseai.fashion.domain.model;

import java.util.List;

/** Outcome returned to callers and written to the audit trail. */
public record RecommendationResult(
        String subjectId,
        double score,
        RiskLevel riskLevel,
        List<String> reasons,
        String modelVersion) {

    public RecommendationResult {
        reasons = reasons == null ? List.of() : List.copyOf(reasons);
    }
}
