package com.saadshafi.enterpriseai.fashion.application;

import com.saadshafi.enterpriseai.fashion.domain.model.Prediction;
import com.saadshafi.enterpriseai.fashion.domain.model.RecommendationRequest;
import com.saadshafi.enterpriseai.fashion.domain.model.RecommendationResult;
import com.saadshafi.enterpriseai.fashion.domain.policy.RiskPolicy;
import com.saadshafi.enterpriseai.fashion.domain.port.in.AnalyzeRecommendationUseCase;
import com.saadshafi.enterpriseai.fashion.domain.port.out.AuditPort;
import com.saadshafi.enterpriseai.fashion.domain.port.out.ModelInferencePort;
import java.util.Objects;

/**
 * Application service (use case). Framework-free: it only knows ports, which keeps it
 * testable without Spring and lets adapters be swapped (Adapter + Strategy patterns).
 */
public final class RecommendationService implements AnalyzeRecommendationUseCase {

    private final ModelInferencePort inference;
    private final AuditPort audit;
    private final RiskPolicy policy;

    public RecommendationService(ModelInferencePort inference, AuditPort audit, RiskPolicy policy) {
        this.inference = Objects.requireNonNull(inference);
        this.audit = Objects.requireNonNull(audit);
        this.policy = Objects.requireNonNull(policy);
    }

    @Override
    public RecommendationResult analyze(RecommendationRequest request) {
        Prediction prediction = inference.predict(request);
        RecommendationResult result = new RecommendationResult(
                request.subjectId(),
                prediction.score(),
                policy.classify(prediction.score()),
                prediction.reasons(),
                prediction.modelVersion());
        audit.record(request, result);
        return result;
    }
}
