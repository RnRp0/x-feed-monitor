function formatCount(n) {
  if (n >= 1_000_000) return (n / 1_000_000).toFixed(1) + "M";
  if (n >= 1_000) return (n / 1_000).toFixed(1) + "K";
  return String(n);
}

function timeAgo(dateStr) {
  if (!dateStr) return "";
  const date = new Date(dateStr);
  const now = new Date();
  const seconds = Math.floor((now - date) / 1000);
  if (seconds < 60) return `${seconds}s`;
  const minutes = Math.floor(seconds / 60);
  if (minutes < 60) return `${minutes}m`;
  const hours = Math.floor(minutes / 60);
  if (hours < 24) return `${hours}h`;
  const days = Math.floor(hours / 24);
  return `${days}d`;
}

export default function TweetCard({ tweet }) {
  const { user, text, favorite_count, retweet_count, reply_count, view_count, url, created_at, is_retweet, media_urls } = tweet;

  return (
    <a
      href={url}
      target="_blank"
      rel="noopener noreferrer"
      className="tweet-card"
    >
      <div className="tweet-header">
        <img
          src={user.profile_image_url}
          alt={user.name}
          className="avatar"
        />
        <div className="tweet-user-info">
          <span className="display-name">{user.name}</span>
          <span className="username">@{user.screen_name}</span>
          <span className="tweet-time">{timeAgo(created_at)}</span>
        </div>
        {is_retweet && <span className="retweet-badge">RT</span>}
      </div>
      <div className="tweet-text">{text}</div>
      {media_urls.length > 0 && (
        <div className="tweet-media">
          {media_urls.map((src, i) => (
            <img key={i} src={src} alt="" className="tweet-media-img" />
          ))}
        </div>
      )}
      <div className="tweet-stats">
        <span className="stat" title="Replies">
          <svg viewBox="0 0 24 24" width="16" height="16"><path fill="currentColor" d="M1.751 10c0-4.42 3.584-8 8.005-8h4.366c4.49 0 8.129 3.64 8.129 8.13 0 2.25-.893 4.304-2.477 5.834L14.003 21.7a1 1 0 0 1-1.506 0l-5.771-5.736A8.12 8.12 0 0 1 1.751 10zm8.005-6a5.98 5.98 0 0 0-4.225 1.755A5.96 5.96 0 0 0 3.751 10c0 1.665.662 3.205 1.865 4.358l.349.35L13.25 21.7l7.286-6.99.349-.351A6.12 6.12 0 0 0 22.251 10.13C22.251 6.85 19.62 4.22 16.34 4.22z"/></svg>
          {formatCount(reply_count)}
        </span>
        <span className="stat" title="Retweets">
          <svg viewBox="0 0 24 24" width="16" height="16"><path fill="currentColor" d="M4.5 3.88l4.432 4.14-1.364 1.46L5.5 7.55V16c0 1.1.896 2 2 2h4v2h-4c-2.209 0-4-1.79-4-4V7.55L1.432 9.48.068 8.02 4.5 3.88zM16.5 6H12.5V4h4c2.209 0 4 1.79 4 4v8.45l2.068-1.93 1.364 1.46-4.432 4.14-4.432-4.14 1.364-1.46 2.068 1.93V8c0-1.1-.896-2-2-2z"/></svg>
          {formatCount(retweet_count)}
        </span>
        <span className="stat" title="Likes">
          <svg viewBox="0 0 24 24" width="16" height="16"><path fill="currentColor" d="M16.697 5.5c-1.222-.06-2.679.51-3.89 2.16l-.805 1.09-.806-1.09C9.984 6.01 8.526 5.44 7.304 5.5c-1.243.07-2.349.78-2.91 1.91-.552 1.12-.633 2.78.479 4.82 1.074 1.97 3.257 4.27 7.129 6.61 3.87-2.34 6.052-4.64 7.126-6.61 1.111-2.04 1.03-3.7.477-4.82-.56-1.13-1.666-1.84-2.908-1.91zm4.187 7.69c-1.351 2.48-4.001 5.12-8.379 7.67l-.503.3-.504-.3c-4.379-2.55-7.029-5.19-8.382-7.67-1.36-2.5-1.41-4.86-.514-6.67.887-1.79 2.647-2.91 4.601-3.01 1.651-.09 3.368.56 4.798 2.01 1.429-1.45 3.146-2.1 4.796-2.01 1.954.1 3.714 1.22 4.601 3.01.896 1.81.846 4.17-.514 6.67z"/></svg>
          {formatCount(favorite_count)}
        </span>
        {view_count != null && (
          <span className="stat" title="Views">
            <svg viewBox="0 0 24 24" width="16" height="16"><path fill="currentColor" d="M8.75 21V3h2v18h-2zM18.75 21V8.5h2V21h-2zM13.75 21v-9h2v9h-2zM3.75 21v-4h2v4h-2z"/></svg>
            {formatCount(view_count)}
          </span>
        )}
      </div>
    </a>
  );
}
