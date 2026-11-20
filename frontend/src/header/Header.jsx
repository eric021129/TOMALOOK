import "./Header.css";
import Wordmark from "./Wordmark";

function Arrow() {
  return (
    <svg width="7" height="7" viewBox="0 0 10 10" className="dropdown-arrow">
      <path
        d="M1 3 L5 7 L9 3"
        fill="none"
        stroke="currentColor"
        strokeWidth="1.5"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
    </svg>
  );
}

export default function Header() {
  return (
    <header>
      <Wordmark />
      <nav className="category">
        <details name="header-category">
          <summary>
            인물
            <Arrow />
          </summary>
          <div className="dropdown-menu">
            <button>김민하</button>
            <button>김세정 (I.O.I)</button>
            <button>장원영 (IVE)</button>
            <button>레이 (IVE)</button>
            <button>로제 (BLACKPINK)</button>
            <button>지수 (BLACKPINK) </button>
            <button>문가영</button>
            <button>슬기 (Red Velvet) </button>
            <button>카리나 (aespa)</button>
          </div>
        </details>
        <details name="header-category">
          <summary>
            행사 <Arrow />
          </summary>
          <div className="dropdown-menu">
            <button>패션·브랜드 행사</button>
            <button>시상식·레드카펫</button>
            <button>무대·콘서트</button>
            <button>공항 룩</button>
          </div>
        </details>
        <details name="header-category">
          <summary>
            메이크업 부위 <Arrow />
          </summary>
          <div className="dropdown-menu">
            <button>립</button>
            <button>치크</button>
            <button>아이</button>
            <button>베이스</button>
          </div>
        </details>
      </nav>
    </header>
  );
}
