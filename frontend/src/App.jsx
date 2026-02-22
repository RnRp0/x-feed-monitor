import { useState, useCallback } from "react";
import SearchBar from "./components/SearchBar";
import Feed from "./components/Feed";
import { useEventSource } from "./hooks/useEventSource";
import { useAutoScroll } from "./hooks/useAutoScroll";
import "./App.css";

const API_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";
const MAX_TWEETS = 300;

function App() {
  const [tweets, setTweets] = useState([]);
  const [searchResults, setSearchResults] = useState(null);
  const [tweetCount, setTweetCount] = useState(0);
  const { containerRef, autoScroll, doAutoScroll, resumeAutoScroll } =
    useAutoScroll();

  const handleNewTweet = useCallback(
    (tweet) => {
      setTweets((prev) => {
        // Deduplicate
        if (prev.some((t) => t.id === tweet.id)) return prev;
        const updated = [tweet, ...prev];
        if (updated.length > MAX_TWEETS) updated.length = MAX_TWEETS;
        return updated;
      });
      setTweetCount((c) => c + 1);
      doAutoScroll();
    },
    [doAutoScroll]
  );

  useEventSource(handleNewTweet);

  const handleSearch = useCallback(
    async (query) => {
      if (!query.trim()) {
        setSearchResults(null);
        return;
      }
      try {
        const res = await fetch(
          `${API_URL}/api/tweets?q=${encodeURIComponent(query)}&limit=50`
        );
        const data = await res.json();
        setSearchResults(data);
      } catch {
        // fall back to client-side filter
        const q = query.toLowerCase();
        const filtered = tweets.filter(
          (t) =>
            t.text.toLowerCase().includes(q) ||
            t.user.name.toLowerCase().includes(q) ||
            t.user.screen_name.toLowerCase().includes(q)
        );
        setSearchResults(filtered);
      }
    },
    [tweets]
  );

  const displayTweets = searchResults ?? tweets;

  return (
    <div className="app">
      <header className="app-header">
        <h1>X Feed Monitor</h1>
        <div className="header-stats">
          <span className="live-dot" />
          <span>{tweetCount} tweets received</span>
        </div>
      </header>
      <SearchBar onSearch={handleSearch} />
      {searchResults && (
        <div className="search-info">
          Showing {searchResults.length} result
          {searchResults.length !== 1 ? "s" : ""}
          <button onClick={() => setSearchResults(null)}>Clear</button>
        </div>
      )}
      <Feed tweets={displayTweets} containerRef={containerRef} />
      {!autoScroll && !searchResults && (
        <button className="scroll-btn" onClick={resumeAutoScroll}>
          New tweets — scroll to top
        </button>
      )}
    </div>
  );
}

export default App;
