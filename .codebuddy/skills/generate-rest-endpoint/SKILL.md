---
name: generate-rest-endpoint
description: 生成 REST 接口代码（Controller、ApplicationService、测试）。当用户需要为已有项目新增 REST 接口时触发。触发关键词：新增接口、加接口、rest endpoint、create API、生成 Controller。
user-invocable: true
allowed-tools: Read, Write, Edit, Glob, Grep, Bash(ls*)
---

# REST 接口生成 Skill

在已有的 gaia 管理项目中，从 rest-endpoint 模板生成 Controller、ApplicationService 和测试代码。

## 第一步：确认项目路径

向用户确认目标项目路径（`projectPath`），该路径下必须存在 `.gaia/vibecoding.yaml`。

如果不存在，提示用户先执行 `/project-init` 初始化项目。

## 第二步：读取项目配置

读取 `{projectPath}/.gaia/vibecoding.yaml`，获取：

- `architectureMode`：架构模式
- `packageName`：Java 包名
- `scaffoldVersion`：脚手架版本

## 第三步：收集资源名称

向用户确认 `resourceName`（资源名称），如 `order`、`product`、`user-profile`。

将资源名称转换为：
- **slug 形式**：`slugify(resourceName)` — 小写，非字母数字替换为 `-`，如 `order-item`
- **PascalCase**：按非字母数字拆分，每段首字母大写，如 `OrderItem`
- **camelCase**：PascalCase 首字母小写，如 `orderItem`

## 第四步：验证模板兼容性

读取 `{REPO_ROOT}/templates/java/{architectureMode}/rest-endpoint/template.yaml`，检查 `compatibleScaffolds` 是否包含当前项目的 `architectureMode`。

如果不兼容，报错停止。

## 第五步：计算占位符替换表

按照 [rest-endpoint-placeholders.md](references/rest-endpoint-placeholders.md) 中的规则：

| 占位符 | 计算方式 | 示例（resourceName="order-item"） |
|--------|----------|------|
| `__PACKAGE_NAME__` | 项目配置中的 packageName | `com.gaia.order` |
| `__PACKAGE_PATH__` | packageName 中 `.` 替换为 `/` | `com/gaia/order` |
| `__RESOURCE_NAME__` | slugify(resourceName) | `order-item` |
| `__RESOURCE_NAME_PASCAL__` | PascalCase(resourceName) | `OrderItem` |
| `__RESOURCE_NAME_CAMEL__` | camelCase(resourceName) | `orderItem` |

## 第六步：生成模板文件

1. 使用 Glob 列出 `{REPO_ROOT}/templates/java/{architectureMode}/rest-endpoint/files/` 下所有文件
2. 对每个模板文件：
   a. Read 读取模板内容
   b. 替换所有 `__PLACEHOLDER__`
   c. 替换文件路径中的占位符（如 `__PACKAGE_PATH__`、`__RESOURCE_NAME_PASCAL__`）
   d. 检查目标文件是否已存在，如果已存在则报错停止
   e. Write 写入到 `{projectPath}/{替换后的相对路径}`

### 按架构模式生成的文件

**lightweight-layered**（3 个文件）：
1. `src/main/java/{PACKAGE_PATH}/application/service/{ResourcePascal}ApplicationService.java`
2. `src/main/java/{PACKAGE_PATH}/interfaces/rest/{ResourcePascal}Controller.java`
3. `src/test/java/{PACKAGE_PATH}/interfaces/rest/{ResourcePascal}ControllerTest.java`

**full-ddd**（5 个文件）：
1. `src/main/java/{PACKAGE_PATH}/application/service/{ResourcePascal}ApplicationService.java`
2. `src/main/java/{PACKAGE_PATH}/domain/model/{ResourcePascal}View.java`
3. `src/main/java/{PACKAGE_PATH}/infrastructure/repository/{ResourcePascal}Repository.java`
4. `src/main/java/{PACKAGE_PATH}/interfaces/rest/{ResourcePascal}Controller.java`
5. `src/test/java/{PACKAGE_PATH}/interfaces/rest/{ResourcePascal}ControllerTest.java`

## 第七步：更新生成清单

读取 `{projectPath}/.gaia/generated-manifest.json`，追加新条目：

```json
{
  "action": "template-generate",
  "source": "templates/java/{architectureMode}/rest-endpoint",
  "files": ["{本次生成的所有文件相对路径}"],
  "timestamp": "{当前时间 ISO 格式}",
  "metadata": {
    "resourceName": "{resourceName}",
    "templateName": "rest-endpoint",
    "architectureMode": "{architectureMode}"
  },
  "templateVersion": "{from template.yaml}"
}
```

## 第八步：报告结果

输出：
- 生成的文件列表
- 建议用户执行 `/rule-check` 校验生成结果
- 提示：如需 DTO/Assembler，可执行 `/generate-dto-assembler`
