package __PACKAGE_NAME__.domain.model;

public record __RESOURCE_NAME_PASCAL__View(String value) {

    public static __RESOURCE_NAME_PASCAL__View defaultView() {
        return new __RESOURCE_NAME_PASCAL__View("__RESOURCE_NAME__");
    }
}
