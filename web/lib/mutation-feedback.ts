/** Run a write first, notify the caller that it was saved, then refresh dependent reads. */
export async function saveThenRefresh<T>(
  save: () => Promise<T>,
  onSaved: (result: T) => void,
  refresh: () => Promise<unknown>,
): Promise<{ result: T; refreshed: boolean }> {
  const result = await save();
  onSaved(result);
  try {
    await refresh();
    return { result, refreshed: true };
  } catch {
    return { result, refreshed: false };
  }
}
