package com.saadshafi.enterpriseai.fashion.application;

import static org.assertj.core.api.Assertions.assertThat;

import com.saadshafi.enterpriseai.fashion.domain.model.Prediction;
import com.saadshafi.enterpriseai.fashion.domain.model.RiskLevel;
import com.saadshafi.enterpriseai.fashion.domain.model.RecommendationRequest;
import com.saadshafi.enterpriseai.fashion.domain.model.RecommendationResult;
import com.saadshafi.enterpriseai.fashion.domain.policy.RiskPolicy;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.Test;

class RecommendationServiceTest {

    private final List<RecommendationResult> audited = new ArrayList<>();

    private RecommendationService serviceReturning(double score) {
        return new RecommendationService(
                request -> new Prediction(score, List.of("feature_a"), "test-1"),
                (request, result) -> audited.add(result),
                new RiskPolicy(0.5, 0.8));
    }

    @Test
    void classifiesHighScoresAsHighRiskAndAuditsTheDecision() {
        RecommendationResult result = serviceReturning(0.93).analyze(new RecommendationRequest("abc-123", Map.of("amount", 950.0)));

        assertThat(result.riskLevel()).isEqualTo(RiskLevel.HIGH);
        assertThat(result.modelVersion()).isEqualTo("test-1");
        assertThat(audited).containsExactly(result);
    }

    @Test
    void classifiesLowScoresAsLowRisk() {
        RecommendationResult result = serviceReturning(0.1).analyze(new RecommendationRequest("abc-123", Map.of()));

        assertThat(result.riskLevel()).isEqualTo(RiskLevel.LOW);
    }
}
