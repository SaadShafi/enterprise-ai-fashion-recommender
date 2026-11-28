package com.saadshafi.enterpriseai.fashion.adapter.in.web;

import com.saadshafi.enterpriseai.fashion.domain.experiment.ExperimentAssigner;
import jakarta.validation.constraints.Pattern;
import java.util.List;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.security.oauth2.jwt.Jwt;
import org.springframework.validation.annotation.Validated;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

/** Returns the ranking variant for the signed-in shopper (identity from the JWT only). */
@Validated
@RestController
@RequestMapping("/api/v1/experiments")
public class ExperimentController {

    private final ExperimentAssigner assigner = new ExperimentAssigner(List.of(
            new ExperimentAssigner.Arm("control", 50),
            new ExperimentAssigner.Arm("diversity-boost", 50)));

    @GetMapping("/{experiment}/arm")
    public Assignment arm(@AuthenticationPrincipal Jwt jwt,
            @PathVariable @Pattern(regexp = "[a-z0-9-]{1,40}") String experiment) {
        return new Assignment(experiment, assigner.assign(experiment, jwt.getSubject()));
    }

    public record Assignment(String experiment, String arm) {
    }
}
