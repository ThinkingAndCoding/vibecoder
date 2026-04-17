package __PACKAGE_NAME__.interfaces.rest;

import __PACKAGE_NAME__.application.service.HealthApplicationService;
import __PACKAGE_NAME__.interfaces.rest.assembler.HealthAssembler;
import __PACKAGE_NAME__.interfaces.rest.dto.HealthResponse;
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
