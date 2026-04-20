package com.example.order.application.service;

import org.springframework.stereotype.Service;

@Service
public class HealthApplicationService {

    public String health() {
        return "ok";
    }
}
