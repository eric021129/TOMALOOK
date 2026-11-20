import "./archive.css";
import testImage from "../assets/test.png";

function ArchiveCard() {
  return (
    <button className="look-card" type="button">
      <img src={testImage} alt="" />

      <span className="look-card__body">
        <span className="look-card__category">브랜드 행사</span>

        <strong className="look-card__name">
          장원영 <span>(IVE)</span>
        </strong>

        <svg
          width="16"
          height="16"
          viewBox="0 0 24 24"
          fill="none"
          stroke="currentColor"
          strokeWidth="1.5"
          strokeLinecap="round"
          strokeLinejoin="round"
          aria-hidden="true"
        >
          <path d="M4.5 12h14.25M13 6.5l5.5 5.5-5.5 5.5" />
        </svg>

        <span className="look-card__event">
          디올 2027 봄·여름 여성복 컬렉션 쇼
        </span>
      </span>
    </button>
  );
}

export default function Archive() {
  return (
    <div className="archive">
      <div className="archive-text">
        <h2>Look Archive</h2>
        <p>Which look is your fave?</p>
      </div>
      <div className="archive-cards">
        <ArchiveCard />
        <ArchiveCard />
        <ArchiveCard />
        <ArchiveCard />
        <ArchiveCard />
        <ArchiveCard />
        <ArchiveCard />
        <ArchiveCard />
        <ArchiveCard />
        <ArchiveCard />
        <ArchiveCard />
        <ArchiveCard />
        <ArchiveCard />
        <ArchiveCard />
        <ArchiveCard />
      </div>
    </div>
  );
}
