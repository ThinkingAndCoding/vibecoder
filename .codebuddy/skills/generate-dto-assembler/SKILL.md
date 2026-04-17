---
name: generate-dto-assembler
description: 生成 DTO/Assembler 代码（Request、Response、Assembler、测试）。当用户需要为已有项目新增 DTO 和 Assembler 时触发。触发关键词：新增 DTO、加 Assembler、generate DTO、创建传输对象。
user-invocable: true
allowed-tools: Read, Write, Edit, Glob, Grep, Bash(ls*)
---

# DTO/Assembler 生成 Skill

在已有的 gaia 管理项目中，从 dto-assembler 模板生成 Request、Response、Assembler 和测试代码。

## 第一步：确认项目路径

向用户确认目标项目路径（`projectPath`），该路径下必须存在 `.gaia/vibecoding.yaml`。

如果不存在，提示用户先执行 `/project-init` 初始化项目。

## 第二步：读取项目配置

读取 `{projectPath}/.gaia/vibecoding.yaml`，获取：

- `architectureMode`：架构模式
- `packageName`：Java 包名

## 第三步：收集资源名称

向用户确认 `resourceName`（资源名称），如 `order`、`product`、`user-profile`。

将资源名称转换为：
- **slug 形式**：`slugify(resourceName)` — 小写，非字母数字替换为 `-`
- **PascalCase**：按非字母数字拆分，每段首字母大写
- **camelCase**：PascalCase 首字母小写

## 第四步：验证模板兼容性

读取 `{REPO_ROOT}/templates/java/{architectureMode}/dto-assembler/template.yaml`，检查 `compatibleScaffolds` 是否包含当前项目的 `architectureMode`。

如果不兼容，报错停止。

## 第五步：计算占位符替换表

| 占位符 | 计算方式 | 示例（resourceName="order-item"） |
|--------|----------|------|
| `__PACKAGE_NAME__` | 项目配置中的 packageName | `com.gaia.order` |
| `__PACKAGE_PATH__` | packageName 中 `.` 替换为 `/` | `com/gaia/order` |
| `__RESOURCE_NAME__` | slugify(resourceName) | `order-item` |
| `__RESOURCE_NAME_PASCAL__` | PascalCase(resourceName) | `OrderItem` |
| `__RESOURCE_NAME_CAMEL__` | camelCase(resourceName) | `orderItem` |

## 第六步：生成模板文件

1. 使用 Glob 列出 `{REPO_ROOT}/templates/java/{architectureMode}/dto-assembler/files/` 下所有文件
2. 对每个模板文件：
   a. Read 读取模板内容
   b. 替换所有 `__PLACEHOLDER__`
   c. 替换文件路径中的占位符
   d. 检查目标文件是否已存在，如果已存在则报错停止
   e. Write 写入到 `{projectPath}/{替换后的相对路径}`

### 按架构模式生成的文件

**lightweight-layered**（4 个文件）：
1. `src/main/java/{PACKAGE_PATH}/interfaces/rest/dto/{ResourcePascal}Request.java`
2. `src/main/java/{PACKAGE_PATH}/interfaces/rest/dto/{ResourcePascal}Response.java`
3. `src/main/java/{PACKAGE_PATH}/interfaces/rest/assembler/{ResourcePascal}Assembler.java`
4. `src/test/java/{PACKAGE_PATH}/interfaces/rest/assembler/{ResourcePascal}AssemblerTest.java`

**full-ddd**（4 个文件，Assembler 引用 domain.model.View）：
1. `src/main/java/{PACKAGE_PATH}/interfaces/rest/dto/{ResourcePascal}Request.java`
2. `src/main/java/{PACKAGE_PATH}/interfaces/rest/dto/{ResourcePascal}Response.java`
3. `src/main/java/{PACKAGE_PATH}/interfaces/rest/assembler/{ResourcePascal}Assembler.java` — 此文件 import `{PACKAGE_NAME}.domain.model.{RESOURCE_NAME_PASCAL}View`
4. `src/test/java/{PACKAGE_PATH}/interfaces/rest/assembler/{ResourcePascal}AssemblerTest.java` — 此文件 import `{PACKAGE_NAME}.domain.model.{RESOURCE_NAME_PASCAL}View`

## 第七步：更新生成清单

读取 `{projectPath}/.gaia/generated-manifest.json`，追加新条目：

```json
{
  "action": "template-generate",
  "source": "templates/java/{architectureMode}/dto-assembler",
  "files": ["{本次生成的所有文件相对路径}"],
  "timestamp": "{当前时间 ISO 格式}",
  "metadata": {
    "resourceName": "{resourceName}",
    "templateName": "dto-assembler",
    "architectureMode": "{architectureMode}"
  },
  "templateVersion": "{from template.yaml}"
}
```

## 第八步：提示关联更新

提醒用户：生成 DTO/Assembler 后，对应的 Controller 应更新使用新的 Request/Response/Assembler 类型。

建议执行 `/rule-check` 校验生成结果。
