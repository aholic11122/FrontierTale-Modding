"""开拓物语制作文件离线自检，使用随附版本的索引。仅使用 Python 3 标准库。"""

import argparse
import json
import re
import stat
import sys
from pathlib import Path


# 工具随同一版本的工程规范和公开素材索引一起分发。
KIT = Path(__file__).resolve().parent
SPAWN = "e772cae48f78a27409386ce142a50d23"
HOME = "e019a51271c6ad54eaa6c6c6a28a0be0"
WALL = "f8971dc66e1feca4987093f10f01deed"
TYPES = {"object": dict, "array": list, "integer": int, "number": (int, float),
         "string": str, "boolean": bool}


def read_json(path):
    """逐对象检查重复字段，以免普通 JSON 解析悄悄覆盖前一项。"""
    def unique_fields(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError(f"重复 JSON 字段 {key!r}")
            result[key] = value
        return result

    def invalid_number(value):
        raise ValueError(f"JSON 数值无效：{value}")

    with path.open(encoding="utf-8-sig") as stream:
        return json.load(stream, object_pairs_hook=unique_fields, parse_constant=invalid_number)


def check_fields(value, rule, defs, where):
    """按公开规范检查必填字段、基本类型和标识符格式，供后续引用检查使用。"""
    if "$ref" in rule:
        rule = defs[rule["$ref"].rsplit("/", 1)[1]]
    kind = rule.get("type")
    if kind and (not isinstance(value, TYPES[kind]) or
                 (kind in ("integer", "number") and isinstance(value, bool))):
        raise ValueError(f"{where} 应为 {kind}")
    # 游戏区分整数、浮点和布尔值；Python 的 True 与 1 需要按类型区分。
    if "const" in rule and (type(value) is not type(rule["const"]) or value != rule["const"]):
        raise ValueError(f"{where} 应为 {rule['const']!r}")
    if "enum" in rule and not any(type(value) is type(item) and value == item for item in rule["enum"]):
        raise ValueError(f"{where} 应从 {rule['enum']} 中选择")
    if isinstance(value, dict):
        for key in rule.get("required", []):
            if key not in value:
                raise ValueError(f"{where} 缺少 {key}")
        for key, child in value.items():
            child_rule = rule.get("properties", {}).get(key, rule.get("additionalProperties", True))
            if child_rule is False:
                raise ValueError(f"{where}.{key} 是未知字段")
            if isinstance(child_rule, dict):
                check_fields(child, child_rule, defs, f"{where}.{key}")
    elif isinstance(value, list):
        if "items" in rule:
            for index, child in enumerate(value):
                check_fields(child, rule["items"], defs, f"{where}[{index}]")
    elif isinstance(value, str) and "pattern" in rule and not re.search(rule["pattern"], value):
        raise ValueError(f"{where} 格式无效：{value!r}")


def check_resource(folder, relative, extensions):
    """和游戏一样逐级检查相对路径、扩展名、链接和文件是否存在。"""
    parts = relative.replace("\\", "/").split("/")
    if ":" in relative or any(part in ("", ".", "..") for part in parts):
        raise ValueError(f"资源路径须指向工程目录内的文件：{relative}")
    path = folder
    for part in parts:
        path = path / part
        info = path.lstat()
        if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
            raise ValueError(f"资源路径包含文件系统链接：{relative}")
    if not stat.S_ISREG(info.st_mode) or path.suffix.lower() not in extensions:
        raise ValueError(f"资源文件或扩展名无效：{relative}")


class Checker:
    """收集可判定错误、依赖索引和需要进游戏核实的事项。"""

    def __init__(self):
        self.schema = read_json(KIT / "project.schema.json")
        defs = self.schema["$defs"]
        self.roles = {"map": set(defs["mapRole"]["enum"]), "assets": set(defs["assetRole"]["enum"])}
        catalogs = sorted(KIT.glob("catalog-*.json"))
        if len(catalogs) != 1:
            raise ValueError(f"{KIT} 中应有一份对应版本的 catalog-*.json，找到 {len(catalogs)} 份")
        catalog = read_json(catalogs[0])
        self.builtin = {row["id"]: row for row in catalog["builtin"]}
        self.models = {row["model"] for row in catalog["builtin"] if row["role"] == "monster"}
        self.items = {row["id"] for row in catalog["items"]}
        self.projects = {}  # 工程编号对应源文件与稳定对象编号索引。
        self.external = set()  # 只随附成品清单的依赖。
        self.pending = set()
        self.errors = []

    def load(self, path, dependency):
        """目录优先取制作文件。成品仅登记其编号，修订内容交给游戏核验。"""
        if path.is_dir():
            source = path / "project.json"
            path = source if source.exists() or not dependency else path / "manifest.json"
        data = read_json(path)
        if dependency and path.name.lower() == "manifest.json":
            if not isinstance(data, dict) or not isinstance(data.get("id"), str) or not data["id"]:
                raise ValueError("成品 manifest.json 缺少有效 id")
            self.external.add(data["id"])
            self.pending.add(f"成品 {data['id']} 的安装状态、修订及注册内容")
            return
        check_fields(data, self.schema, self.schema["$defs"], "project")
        project_id = data["projectId"]
        if project_id in self.projects:
            raise ValueError(f"工程编号 {project_id} 重复，先前文件为 {self.projects[project_id][0]}")
        objects = {}
        for row in data["objects"]:
            if row["id"] in objects:
                self.errors.append(f"{path} · 重复对象 id：{row['id']}")
            objects[row["id"]] = row
        self.projects[project_id] = (path, data, objects)

    def reference(self, ref, field, accept, where):
        """current 只可对照随附工程的条目；历史摘要与底图继承需看实际修订。"""
        package, item = ref["package"], ref["id"]
        expected = "map" if field == "destination" else "assets"
        if ref["revision"] != "current":
            self.pending.add(f"{where} 引用历史修订 {package}/{item}@{ref['revision']}")
            return
        if package not in self.projects:
            source = "仅提供成品" if package in self.external else "未随附制作文件"
            self.pending.add(f"{where} 需要 {expected} {package}/{item}（{source}）")
            return
        _, project, objects = self.projects[package]
        if project["kind"] != expected:
            raise ValueError(f"{field} 所需工程类型为 {expected}，实际为 {project['kind']}")
        if item not in objects:
            if "base" in project:
                self.pending.add(f"{where} 的条目 {package}/{item} 需要合并底图后核验")
                return
            raise ValueError(f"{field} 引用的工程 {package} 没有条目 {item}")
        if objects[item]["role"] not in accept:
            raise ValueError(f"{field} 引用条目 {package}/{item} 的角色 {objects[item]['role']} 不适用")

    def builtin_entry(self, identifier, field):
        """仅接受本版公开索引中可供作者选取的内置原件。"""
        if identifier not in self.builtin:
            raise ValueError(f"{field} 内置编号未收录于随附索引：{identifier}")
        return self.builtin[identifier]

    def object(self, row, kind, folder, where):
        """核对地图原件、素材包角色、自有资源及跨作品引用。"""
        role = row["role"]
        if role not in self.roles[kind]:
            hint = "；地图直接摆原件写 prop，引用素材包写 placement + source" if role in ("merchant", "encounter") else ""
            raise ValueError(f"{kind} 不接受角色 {role}{hint}")
        builtin = self.builtin_entry(row["builtin"], "builtin") if "builtin" in row else {}
        merchant = builtin.get("group") == "特殊物件" and builtin.get("id") not in (HOME, WALL)
        if role == "merchant" and not merchant:
            raise ValueError("素材包 merchant 需要商人原件")
        if role == "encounter" and (row.get("builtin") != SPAWN or "spawnSettings" not in row):
            raise ValueError("素材包 encounter 需要刷怪点原件和 spawnSettings")
        if builtin and role not in ("merchant", "encounter") and (
                kind != "map" or "source" in row or role != builtin["role"]):
            raise ValueError(f"builtin 与工程类型、来源或角色 {role} 不匹配")
        if ("goods" in row or "shop" in row) and not merchant:
            raise ValueError("自定义货架或商店编号需要配置在商人原件上")
        if "spawnSettings" in row and row.get("builtin") != SPAWN:
            raise ValueError("spawnSettings 需要配置在刷怪点原件上")
        if role == "placement" and "source" not in row:
            raise ValueError("placement 缺少 source")
        if "source" in row:
            if kind == "assets":
                raise ValueError("素材包内不能使用摆放引用 source")
            self.reference(row["source"], "source", self.roles["assets"] - {"tile", "shape"}, where)
        if "destination" in row:
            self.reference(row["destination"], "destination", {"spawn"}, where)
        for field, suffixes in (("png", {".png"}), ("atlasFile", {".png"}), ("modelFile", {".obj", ".fbx"})):
            if field in row:
                check_resource(folder, row[field], suffixes)
        if "propSettings" in row:
            entry = self.builtin_entry(row["propSettings"]["prefab"], "propSettings.prefab")
            if not entry["functionalTemplate"]:
                raise ValueError("propSettings.prefab 不是可制作的功能模板")
        if row.get("art", {}).get("kind") == "template":
            self.builtin_entry(row["art"].get("source"), "art.source")
        for good in row.get("goods", []):
            if good["item"] not in self.items:
                self.pending.add(f"{where} 的商品 {good['item']} 未收录于公开道具索引，请核对游戏配表")
        monsters = [row.get("monster", {})]
        for index, choice in enumerate(row.get("spawnSettings", {}).get("choices", [])):
            if "model" not in choice and "monster" not in choice:
                raise ValueError(f"spawnSettings.choices[{index}] 需要 model 或 monster")
            monsters.append(choice.get("monster", choice))
        for monster in monsters:
            if "sdk" in monster:
                self.pending.add(f"代码怪物 {monster['sdk']} 需要进游戏验证注册")
            elif "model" in monster and monster["model"] not in self.models:
                raise ValueError(f"怪物模型编号未收录于本版索引：{monster['model']}")

    def check(self):
        """每个对象、格子独立报告问题，保留同一作品的其他检查结果。"""
        for path, project, _ in self.projects.values():
            kind = project["kind"]
            if "base" in project:
                self.pending.add(f"{path} 的底图 {project['base']['id']} 需要游戏加载并合并")
            for row in project["objects"]:
                where = f"{path} · objects[{row['id']}]"
                try:
                    self.object(row, kind, path.parent, where)
                except (ValueError, OSError) as exc:
                    self.errors.append(f"{where} · {exc}")
            seen = set()
            for index, tile in enumerate(project.get("tiles", [])):
                where = f"{path} · tiles[{index}]"
                cell = (tile["x"], tile["z"], tile.get("layer", 0))
                if cell in seen:
                    self.errors.append(f"{where} · 同层重复格 (x,z,layer)={cell}")
                seen.add(cell)
                try:
                    for field, category in (("builtin", "tile"), ("rule", "shape")):
                        if field in tile and self.builtin_entry(tile[field], field)["category"] != category:
                            raise ValueError(f"{field} 需要 {category} 原件")
                    for field, role in (("source", "tile"), ("shape", "shape")):
                        if field in tile:
                            self.reference(tile[field], field, {role}, where)
                except ValueError as exc:
                    self.errors.append(f"{where} · {exc}")


def main():
    """返回码 1 表示有已确认的错误；未核验事项单列。"""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path, help="地图或素材包目录，也可以给出 project.json 路径")
    parser.add_argument("-d", "--dependency", action="append", default=[], type=Path,
                        help="依赖工程目录、project.json 或成品 manifest.json；可重复指定")
    args = parser.parse_args()
    try:
        checker = Checker()
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(f"错误：无法读取同目录的规范或素材索引 · {exc}", file=sys.stderr)
        return 1
    for path, dependency in [(args.project, False)] + [(p, True) for p in args.dependency]:
        try:
            checker.load(path, dependency)
        except (OSError, ValueError, RecursionError) as exc:
            checker.errors.append(f"{path} · {exc}")
    checker.check()
    for issue in checker.errors:
        print(f"错误：{issue}")
    for issue in sorted(checker.pending):
        print(f"未核验：{issue}")
    print(f"已读取 {len(checker.projects)} 个制作工程，{len(checker.errors)} 个错误，{len(checker.pending)} 项待核验。")
    print("此工具检查字段结构、资源路径、公开原件和随附工程引用。完整参数、正式修订及玩法效果请在游戏内验证。")
    return int(bool(checker.errors))


if __name__ == "__main__":
    sys.exit(main())
