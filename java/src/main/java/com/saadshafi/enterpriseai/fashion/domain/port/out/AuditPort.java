package com.saadshafi.enterpriseai.fashion.domain.port.out;

import com.saadshafi.enterpriseai.fashion.domain.model.RecommendationRequest;
import com.saadshafi.enterpriseai.fashion.domain.model.RecommendationResult;

/** Outbound port for the audit trail (log, database or event store). */
@FunctionalInterface
public interface AuditPort {

    void record(RecommendationRequest request, RecommendationResult result);
}
