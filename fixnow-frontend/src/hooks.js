import { useCallback, useEffect, useState } from "react";

// Loads data and exposes reload() for use after an action.
export function useLoad(fn, deps = []) {
  const [state, setState] = useState({ data: null, error: "", loading: true });
  const reload = useCallback(async () => {
    try {
      setState({ data: await fn(), error: "", loading: false });
    } catch (e) {
      setState((s) => ({ ...s, error: e.message, loading: false }));
    }
  }, deps); // eslint-disable-line react-hooks/exhaustive-deps
  useEffect(() => { reload(); }, [reload]);
  return { ...state, reload };
}

// Runs one action at a time and keeps its error message.
export function useAction() {
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const run = async (fn) => {
    setBusy(true); setError("");
    try { await fn(); return true; }
    catch (e) { setError(e.message); return false; }
    finally { setBusy(false); }
  };
  return { busy, error, run };
}
