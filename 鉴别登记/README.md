# 鉴别登记

`manifest.json` 保存用户已确认目录的文件快照，`INDEX.md` 是自动生成的索引。快照包括登记时间、文件名、SHA-256、字节数、修改时间和子树摘要。

登记表示用户已经核对过该目录当时的内容。空登记册只表示没有可比对的基线；哈希一致只证明内容未变，不代替卡面核验。

## 检查

在仓库根目录运行：

```bash
python3 -B scripts/verify_dir.py check
python3 -B scripts/verify_dir.py status json-db/en
python3 -B scripts/verify_dir.py list
```

状态含义：`✓` 已登记且内容一致；`✗` 未登记；`◐` 已偏离基线。

## 登记与修改

用户明确确认目录已鉴别后，才建立或更新基线。例如：

```bash
python3 -B scripts/verify_dir.py mark "json-db/en/01WAR/0101 Cadenza" --note "实卡逐张核对"
```

已登记目录中的新增、删除、改名和内容修改均需用户授权。发现差异后先报告，不自行修复、回滚或重置基线。批量处理应排除未经授权的已登记目录。

撤销使用 `unmark`，同样须经用户授权。索引用 `python3 -B scripts/verify_dir.py index` 重建；不要手改登记数据或伪造时间戳。

Git 保存版本演变，登记册标识用户确认过的状态。重新登记会保存旧基线的摘要元数据，完整旧文件需要通过 Git 或独立备份追溯。
