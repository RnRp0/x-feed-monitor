import TweetCard from "./TweetCard";

export default function Feed({ tweets, containerRef }) {
  if (tweets.length === 0) {
    return (
      <div className="feed" ref={containerRef}>
        <div className="empty-state">
          Waiting for tweets...
        </div>
      </div>
    );
  }

  return (
    <div className="feed" ref={containerRef}>
      {tweets.map((tweet) => (
        <TweetCard key={tweet.id} tweet={tweet} />
      ))}
    </div>
  );
}
