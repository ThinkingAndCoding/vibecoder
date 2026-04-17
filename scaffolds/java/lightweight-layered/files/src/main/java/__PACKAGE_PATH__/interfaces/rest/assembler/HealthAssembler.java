package __PACKAGE_NAME__.interfaces.rest.assembler;

import __PACKAGE_NAME__.interfaces.rest.dto.HealthResponse;

public class HealthAssembler {

    public static HealthResponse toResponse(String status) {
        return new HealthResponse(status);
    }
}
