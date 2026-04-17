package __PACKAGE_NAME__.interfaces.rest.assembler;

import __PACKAGE_NAME__.domain.model.__RESOURCE_NAME_PASCAL__View;
import __PACKAGE_NAME__.interfaces.rest.dto.__RESOURCE_NAME_PASCAL__Request;
import __PACKAGE_NAME__.interfaces.rest.dto.__RESOURCE_NAME_PASCAL__Response;
import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;

class __RESOURCE_NAME_PASCAL__AssemblerTest {

    @Test
    void shouldConvertViewToResponse() {
        __RESOURCE_NAME_PASCAL__View view = new __RESOURCE_NAME_PASCAL__View("test");
        __RESOURCE_NAME_PASCAL__Response response = __RESOURCE_NAME_PASCAL__Assembler.toResponse(view);
        assertNotNull(response);
        assertEquals("test", response.id());
    }

    @Test
    void shouldConvertRequestToDomain() {
        __RESOURCE_NAME_PASCAL__Request request = new __RESOURCE_NAME_PASCAL__Request("test");
        __RESOURCE_NAME_PASCAL__View view = __RESOURCE_NAME_PASCAL__Assembler.toDomain(request);
        assertEquals("test", view.value());
    }
}
