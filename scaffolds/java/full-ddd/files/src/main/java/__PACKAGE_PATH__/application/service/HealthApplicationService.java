package __PACKAGE_NAME__.application.service;

import __PACKAGE_NAME__.domain.model.HealthStatus;
import org.springframework.stereotype.Service;

@Service
public class HealthApplicationService {

    public String health() {
        return HealthStatus.ok().value();
    }
}
