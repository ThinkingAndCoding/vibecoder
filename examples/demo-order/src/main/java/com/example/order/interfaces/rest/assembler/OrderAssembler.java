package com.example.order.interfaces.rest.assembler;

import com.example.order.interfaces.rest.dto.OrderRequest;
import com.example.order.interfaces.rest.dto.OrderResponse;

public class OrderAssembler {

    public static OrderResponse toResponse(String id, String name) {
        return new OrderResponse(id, name);
    }

    public static String toDomain(OrderRequest request) {
        return request.name();
    }
}
