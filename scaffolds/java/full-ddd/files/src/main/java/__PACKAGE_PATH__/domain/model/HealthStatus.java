package __PACKAGE_NAME__.domain.model;

public record HealthStatus(String value) {

    public static HealthStatus ok() {
        return new HealthStatus("ok");
    }
}
