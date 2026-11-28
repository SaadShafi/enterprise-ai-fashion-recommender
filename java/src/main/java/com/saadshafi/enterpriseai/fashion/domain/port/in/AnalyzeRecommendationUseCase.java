package com.saadshafi.enterpriseai.fashion.domain.port.in;

import com.saadshafi.enterpriseai.fashion.domain.model.RecommendationRequest;
import com.saadshafi.enterpriseai.fashion.domain.model.RecommendationResult;

/** Inbound port (driving side): what the outside world can ask this service to do. */
public interface AnalyzeRecommendationUseCase {

    RecommendationResult analyze(RecommendationRequest request);
}
