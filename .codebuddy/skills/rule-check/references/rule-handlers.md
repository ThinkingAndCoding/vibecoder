# 规则处理器参考

每个规则 handler 是一个 AI 使用 Read/Grep/Glob/Bash 工具执行的检查过程。

## required_path

**目的**：验证项目必需路径是否存在。

**步骤**：
1. 对 `params.paths` 中的每个路径：
   a. 执行 `test -e "{projectPath}/{path}" && echo EXISTS || echo MISSING`
   b. 如果 MISSING，添加违规："Missing required path: {path}"

**示例规则定义**：
```yaml
handler: required_path
params:
  paths:
    - pom.xml
    - .gaia/vibecoding.yaml
    - src/main/java
    - src/test/java
```

## managed_zones

**目的**：验证生成文件是否在受控目录内。

**步骤**：
1. 读取 `{projectPath}/.gaia/generated-manifest.json`
2. 获取 `managedZones`（从配置，默认 `["src/main/java", "src/main/resources", "src/test/java"]`）
3. 对 manifest 中每个 entry 的每个 file：
   a. 如果 file 以 `src/` 开头，但不以任何 managedZone 开头，添加违规："Generated file outside managed zones: {file}"

## forbidden_markers

**目的**：检测禁止的文本/pom 标记。

**步骤**：
1. **pomMarkers 检查**：
   a. 读取 `{projectPath}/pom.xml`
   b. 对 `params.pomMarkers`（或配置中的 `forbiddenPomMarkers`）中的每个关键词
   c. 如果关键词出现在 pom 内容中，添加违规："Forbidden marker found in pom.xml: {keyword}"
2. **textMarkers 检查**：
   a. 对 `params.textMarkers`（或配置中的 `forbiddenTextMarkers`）中的每个标记
   b. 使用 Grep 在 `{projectPath}/src/` 下搜索该标记（排除 .jar/.class 文件）
   c. 对每个匹配，添加违规："Forbidden marker '{marker}' found in {relativePath}"

**示例**：
```yaml
handler: forbidden_markers
params:
  pomMarkers:
    - spring-boot-starter-data-jpa
  textMarkers:
    - TODO
    - FIXME
```

## tests_required

**目的**：验证测试文件是否存在。

**步骤**：
1. 检查 `{projectPath}/src/test/java/` 是否存在
2. 如果不存在，添加违规："No src/test/java directory found"，结束
3. 如果存在，使用 Glob 搜索 `*.java` 文件
4. 如果没有 Java 文件，添加违规："No Java tests found under src/test/java"

## layer_dependency

**目的**：检测禁止的分层依赖。

**步骤**：
1. 对 `params.forbiddenImports`（或配置中的 `layerDependencyRules`）中的每条规则：
   a. 获取 `fromLayer`（如 `interfaces.rest`）和 `toLayer`（如 `infrastructure.repository`）
   b. 将 fromLayer 的 `.` 替换为 `/` 得到路径片段
   c. 在 `{projectPath}/src/main/java/` 下 Glob 搜索包含此路径片段的 `*.java` 文件
   d. 对每个匹配文件，Grep 搜索 `import.*{toLayer的包名形式}`
   e. 如果找到匹配，添加违规："Layer violation: {file} ({fromLayer}) imports from {toLayer}"

**示例**：
```yaml
handler: layer_dependency
params:
  forbiddenImports:
    - fromLayer: "interfaces.rest"
      toLayer: "infrastructure.repository"
    - fromLayer: "domain"
      toLayer: "infrastructure"
```

**注意**：fromLayer/toLayer 是包名的后缀部分。如 `interfaces.rest` 对应包 `{packageName}.interfaces.rest`，路径 `{PACKAGE_PATH}/interfaces/rest/`。Grep 搜索 import 时使用 toLayer 的点分形式。

## naming_convention

**目的**：强制执行每层的类命名规范。

**步骤**：
1. 对 `params.conventions`（或配置中的 `namingConventions`）中的每条规范：
   a. 获取 `layer`（如 `interfaces.rest`）和 `suffix`（如 `Controller`）
   b. 构造路径：`{projectPath}/src/main/java/{layer的.替换为/}/{PACKAGE_PATH}/`
   c. Glob 搜索此路径下的 `*.java` 文件
   d. 对每个文件，检查类名（文件名去掉 .java）是否以 suffix 结尾
   e. 跳过以 `Application` 结尾的类（主类例外）
   f. 如果不以 suffix 结尾，添加违规："Class '{className}' in layer '{layer}' should end with '{suffix}'"

**示例**：
```yaml
handler: naming_convention
params:
  conventions:
    - layer: "interfaces.rest"
      suffix: "Controller"
    - layer: "application.service"
      suffix: "ApplicationService"
```

## large_file

**目的**：检测超过行数限制的文件。

**步骤**：
1. 从 `params.maxLines`（或配置 `qualityGates.maxFileLines`，默认 500）获取限制
2. 从 `params.extensions`（默认 `[".java"]`）获取文件类型
3. 在 `{projectPath}/src/` 下 Glob 搜索匹配扩展名的文件
4. 对每个文件，执行 `wc -l < {filePath}` 获取行数
5. 如果行数 > maxLines，添加违规："File {relativePath} has {lineCount} lines (max: {maxLines})"

## long_method

**目的**：检测超过行数限制的方法。

**步骤**：
1. 从 `params.maxLines`（或配置 `qualityGates.maxMethodLines`，默认 80）获取限制
2. 在 `{projectPath}/src/` 下 Glob 搜索 `.java` 文件
3. 对每个文件：
   a. Read 读取文件内容
   b. 跟踪花括号深度识别方法体：
      - `currentDepth = 0`，`methodStart = null`，`inMethod = false`
      - 遇到 `{`：`currentDepth++`，如果 `currentDepth >= 2` 且不在方法中，标记 `methodStart = 当前行号`，`inMethod = true`
      - 遇到 `}`：如果 `inMethod` 且 `currentDepth == 2`，计算方法长度，如果 > maxLines 则添加违规；`inMethod = false`；`currentDepth--`
   c. 违规消息："Method in {relativePath} starting at line {methodStart} is {length} lines (max: {maxLines})"

## helper_sprawl

**目的**：检测过多的 Util/Helper/Manager 类。

**步骤**：
1. 从 `params.maxCount`（或配置 `qualityGates.maxHelperCount`，默认 3）获取限制
2. 从 `params.patterns`（默认 `["*Util.java", "*Helper.java", "*Utils.java", "*Manager.java"]`）获取模式
3. 在 `{projectPath}/src/main/java/` 下对每个模式 Glob 搜索
4. 计算总匹配数
5. 如果 > maxCount，添加违规："Found {count} Util/Helper/Manager classes (max: {maxCount}): {fileList}"

## process_check

**目的**：仅作文档占位，实际由 hooks/CI 执行。

**步骤**：不执行任何检查，返回空违规列表。
