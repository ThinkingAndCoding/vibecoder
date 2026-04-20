package com.example.order.interfaces.rest;

import com.example.order.application.service.HealthApplicationService;
import com.example.order.interfaces.rest.assembler.HealthAssembler;
import com.example.order.interfaces.rest.dto.HealthResponse;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class HealthController {

    private final HealthApplicationService healthApplicationService;

    public HealthController(HealthApplicationService healthApplicationService) {
        this.healthApplicationService = healthApplicationService;
    }

    @GetMapping("/health")
    public HealthResponse health() {
        return HealthAssembler.toResponse(healthApplicationService.health());
    }
}
