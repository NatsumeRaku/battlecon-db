import { readdir, readFile } from 'node:fs/promises';
import { join, relative, sep } from 'node:path';
import { buildCatalog } from './catalog.js';
import type { CatalogBuildResult, SourceFile } from './catalog.js';

/** Node adapter. All repository source files are read without writes or regeneration. */
export async function readCatalogFiles(repositoryRoot: string): Promise<SourceFile[]> {
  const files: SourceFile[] = [];
  async function visit(directory: string): Promise<void> {
    const entries = await readdir(directory, { withFileTypes: true });
    entries.sort((a, b) => a.name < b.name ? -1 : a.name > b.name ? 1 : 0);
    for (const entry of entries) {
      const path = join(directory, entry.name);
      if (entry.isDirectory()) await visit(path);
      else if (entry.isFile() && entry.name.endsWith('.json')) {
        const sourcePath = relative(repositoryRoot, path).split(sep).join('/');
        const bytes = await readFile(path);
        let text: string;
        try { text = new TextDecoder('utf-8', { fatal: true, ignoreBOM: true }).decode(bytes); }
        catch (cause) { throw new Error(`资料不是有效 UTF-8：${sourcePath}`, { cause }); }
        files.push({ path: sourcePath, text });
      }
    }
  }
  for (const tree of ['en', 'zh', 'zh-diy']) await visit(join(repositoryRoot, 'data', 'cards', tree));
  return files;
}

export async function loadCatalog(repositoryRoot: string): Promise<CatalogBuildResult> {
  return buildCatalog(await readCatalogFiles(repositoryRoot));
}
