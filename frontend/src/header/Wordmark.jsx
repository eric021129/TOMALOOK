import "./Wordmark.css";

function WordmarkEye() {
  return (
    <span className="wordmark-eye">
      O
      <svg
        className="wordmark-lashes"
        viewBox="0 -2.2 18 11.2"
        aria-hidden="true"
      >
        <path
          d="M5.6 8.2C3.3 7.1 1.55 4.85 1.14 1.46C2.3 3.91 4.15 6.2 6.7 7.6Z
                         M8.15 7.7C8.27 5.75 8.43 2.65 8.27 -.85C9.05 .88 9.68 4.07 9.85 7.7Z
                         M12.4 8.2C14.7 7.1 16.45 4.85 16.86 1.46C15.7 3.91 13.85 6.2 11.3 7.6Z"
        />
      </svg>
    </span>
  );
}

export default function Wordmark() {
  return (
    <a className="wordmark" href="#top" aria-label="TOMALOOK 홈">
      TOMAL
      <WordmarkEye />
      <WordmarkEye />K
    </a>
  );
}
