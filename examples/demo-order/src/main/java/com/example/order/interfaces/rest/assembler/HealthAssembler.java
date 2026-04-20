package com.example.order.interfaces.rest.assembler;

import com.example.order.interfaces.rest.dto.HealthResponse;

public class HealthAssembler {

    public static HealthResponse toResponse(String status) {
        return new HealthResponse(status);
    }
}
