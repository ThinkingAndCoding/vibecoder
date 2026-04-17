package __PACKAGE_NAME__.interfaces.rest;

import __PACKAGE_NAME__.application.service.__RESOURCE_NAME_PASCAL__ApplicationService;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/__RESOURCE_NAME__")
public class __RESOURCE_NAME_PASCAL__Controller {

    private final __RESOURCE_NAME_PASCAL__ApplicationService __RESOURCE_NAME_CAMEL__ApplicationService;

    public __RESOURCE_NAME_PASCAL__Controller(__RESOURCE_NAME_PASCAL__ApplicationService __RESOURCE_NAME_CAMEL__ApplicationService) {
        this.__RESOURCE_NAME_CAMEL__ApplicationService = __RESOURCE_NAME_CAMEL__ApplicationService;
    }

    @GetMapping
    public String get() {
        return __RESOURCE_NAME_CAMEL__ApplicationService.get();
    }
}
