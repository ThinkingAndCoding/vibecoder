package __PACKAGE_NAME__.application.service;

import __PACKAGE_NAME__.domain.model.__RESOURCE_NAME_PASCAL__View;
import org.springframework.stereotype.Service;

@Service
public class __RESOURCE_NAME_PASCAL__ApplicationService {

    public String get() {
        return __RESOURCE_NAME_PASCAL__View.defaultView().value();
    }
}
