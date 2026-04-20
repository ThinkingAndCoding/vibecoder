package com.example.order.interfaces.rest.assembler;

import com.example.order.interfaces.rest.dto.OrderRequest;
import com.example.order.interfaces.rest.dto.OrderResponse;
import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;

class OrderAssemblerTest {

    @Test
    void shouldConvertToResponse() {
        OrderResponse response = OrderAssembler.toResponse("1", "test");
        assertNotNull(response);
        assertEquals("1", response.id());
        assertEquals("test", response.name());
    }

    @Test
    void shouldConvertRequestToDomain() {
        OrderRequest request = new OrderRequest("test");
        String domain = OrderAssembler.toDomain(request);
        assertEquals("test", domain);
    }
}
