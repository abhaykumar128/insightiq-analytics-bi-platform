import { useState, useCallback, useEffect } from 'react';

const SIDEBAR_KEY = 'aip-sidebar-collapsed';

export function useSidebar() {
  const [collapsed, setCollapsed] = useState(() => {
    if (typeof window === 'undefined') return false;
    return localStorage.getItem(SIDEBAR_KEY) === 'true';
  });

  useEffect(() => {
    localStorage.setItem(SIDEBAR_KEY, String(collapsed));
  }, [collapsed]);

  const toggle = useCallback(() => setCollapsed((prev) => !prev), []);
  const collapse = useCallback(() => setCollapsed(true), []);
  const expand = useCallback(() => setCollapsed(false), []);

  return { collapsed, toggle, collapse, expand };
}
