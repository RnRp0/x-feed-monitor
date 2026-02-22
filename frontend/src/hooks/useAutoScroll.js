import { useRef, useState, useEffect, useCallback } from "react";

export function useAutoScroll() {
  const containerRef = useRef(null);
  const [autoScroll, setAutoScroll] = useState(true);
  const userScrolledRef = useRef(false);

  const scrollToTop = useCallback(() => {
    if (containerRef.current) {
      containerRef.current.scrollTop = 0;
    }
  }, []);

  // When user scrolls away from top, disable auto-scroll
  const handleScroll = useCallback(() => {
    if (!containerRef.current) return;
    const { scrollTop } = containerRef.current;
    // If scrolled more than 100px from top, user has taken control
    if (scrollTop > 100) {
      if (!userScrolledRef.current) {
        userScrolledRef.current = true;
        setAutoScroll(false);
      }
    } else {
      if (userScrolledRef.current) {
        userScrolledRef.current = false;
        setAutoScroll(true);
      }
    }
  }, []);

  useEffect(() => {
    const el = containerRef.current;
    if (!el) return;
    el.addEventListener("scroll", handleScroll, { passive: true });
    return () => el.removeEventListener("scroll", handleScroll);
  }, [handleScroll]);

  const doAutoScroll = useCallback(() => {
    if (autoScroll) {
      scrollToTop();
    }
  }, [autoScroll, scrollToTop]);

  const resumeAutoScroll = useCallback(() => {
    setAutoScroll(true);
    userScrolledRef.current = false;
    scrollToTop();
  }, [scrollToTop]);

  return { containerRef, autoScroll, doAutoScroll, resumeAutoScroll };
}
