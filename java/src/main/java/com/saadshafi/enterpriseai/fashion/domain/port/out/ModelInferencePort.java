package com.saadshafi.enterpriseai.fashion.domain.port.out;

import com.saadshafi.enterpriseai.fashion.domain.model.Prediction;
import com.saadshafi.enterpriseai.fashion.domain.model.RecommendationRequest;

/** Outbound port (driven side): any model runtime (Python service, ONNX, DJL) can implement it. */
@FunctionalInterface
public interface ModelInferencePort {

    Prediction predict(RecommendationRequest request);
}
