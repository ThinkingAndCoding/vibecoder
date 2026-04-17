package __PACKAGE_NAME__.interfaces.rest.assembler;

import __PACKAGE_NAME__.domain.model.__RESOURCE_NAME_PASCAL__View;
import __PACKAGE_NAME__.interfaces.rest.dto.__RESOURCE_NAME_PASCAL__Request;
import __PACKAGE_NAME__.interfaces.rest.dto.__RESOURCE_NAME_PASCAL__Response;

public class __RESOURCE_NAME_PASCAL__Assembler {

    public static __RESOURCE_NAME_PASCAL__Response toResponse(__RESOURCE_NAME_PASCAL__View view) {
        return new __RESOURCE_NAME_PASCAL__Response(view.value(), view.value());
    }

    public static __RESOURCE_NAME_PASCAL__View toDomain(__RESOURCE_NAME_PASCAL__Request request) {
        return new __RESOURCE_NAME_PASCAL__View(request.name());
    }
}
