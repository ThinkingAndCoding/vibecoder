package __PACKAGE_NAME__.application.service;

import org.springframework.stereotype.Service;

@Service
public class HealthApplicationService {

    public String health() {
        return "ok";
    }
}
