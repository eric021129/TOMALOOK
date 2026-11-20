import "./searchbox.css";

export default function Searchbox() {
  return (
    <section className="searchbox">
      <h1>From ma fave, to ma look</h1>
      <div className="rainbow">
        <p>최애가 그날 쓴 메이크업 제품을 찾아보세요</p>
        <div className="searchbox-input">
          <svg viewBox="0 0 24 24">
            <circle cx="10.5" cy="10.5" r="6.25" />
            <path d="m15.2 15.2 4.5 4.5" />
          </svg>
          <input type="text" placeholder="인물, 브랜드, 제품 검색" />
          <button>검색</button>
        </div>
      </div>
    </section>
  );
}
