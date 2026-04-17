package __PACKAGE_NAME__.interfaces.rest.assembler;

import __PACKAGE_NAME__.interfaces.rest.dto.__RESOURCE_NAME_PASCAL__Request;
import __PACKAGE_NAME__.interfaces.rest.dto.__RESOURCE_NAME_PASCAL__Response;
import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;

class __RESOURCE_NAME_PASCAL__AssemblerTest {

    @Test
    void shouldConvertToResponse() {
        __RESOURCE_NAME_PASCAL__Response response = __RESOURCE_NAME_PASCAL__Assembler.toResponse("1", "test");
        assertNotNull(response);
        assertEquals("1", response.id());
        assertEquals("test", response.name());
    }

    @Test
    void shouldConvertRequestToDomain() {
        __RESOURCE_NAME_PASCAL__Request request = new __RESOURCE_NAME_PASCAL__Request("test");
        String domain = __RESOURCE_NAME_PASCAL__Assembler.toDomain(request);
        assertEquals("test", domain);
    }
}
