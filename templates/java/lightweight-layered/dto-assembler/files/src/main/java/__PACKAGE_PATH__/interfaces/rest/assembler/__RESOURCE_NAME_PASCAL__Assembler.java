package __PACKAGE_NAME__.interfaces.rest.assembler;

import __PACKAGE_NAME__.interfaces.rest.dto.__RESOURCE_NAME_PASCAL__Request;
import __PACKAGE_NAME__.interfaces.rest.dto.__RESOURCE_NAME_PASCAL__Response;

public class __RESOURCE_NAME_PASCAL__Assembler {

    public static __RESOURCE_NAME_PASCAL__Response toResponse(String id, String name) {
        return new __RESOURCE_NAME_PASCAL__Response(id, name);
    }

    public static String toDomain(__RESOURCE_NAME_PASCAL__Request request) {
        return request.name();
    }
}
