import ScoreBar from "./ScoreBar.jsx";

const TYPE_NAMES = {
  informational_semantic: "Информационно-смысловая",
  emotional_psychological: "Эмоционально-психологическая",
  rhetorical_linguistic: "Семантическая",
  manipulation: "Манипулятивный фрагмент",
};

function buildHighlightedParts(text, spans) {
  if (!text || !spans || spans.length === 0) {
    return [{ type: "plain", text }];
  }

  const normalizedSpans = spans
    .filter((span) => Number.isInteger(span.start) && Number.isInteger(span.end))
    .filter((span) => span.start >= 0 && span.end > span.start && span.end <= text.length)
    .sort((a, b) => a.start - b.start);

  const parts = [];
  let cursor = 0;

  for (const span of normalizedSpans) {
    if (span.start < cursor) {
      continue;
    }

    if (span.start > cursor) {
      parts.push({
        type: "plain",
        text: text.slice(cursor, span.start),
      });
    }

    parts.push({
      type: "span",
      text: text.slice(span.start, span.end),
      label: span.label,
      score: span.score,
    });

    cursor = span.end;
  }

  if (cursor < text.length) {
    parts.push({
      type: "plain",
      text: text.slice(cursor),
    });
  }

  return parts;
}

function HighlightedText({ text, spans }) {
  const parts = buildHighlightedParts(text, spans);

  return (
    <div className="highlighted-text">
      {parts.map((part, index) => {
        if (part.type === "plain") {
          return <span key={index}>{part.text}</span>;
        }

        const title = `${TYPE_NAMES[part.label] || part.label}${
          part.score ? ` · ${Math.round(part.score * 100)}%` : ""
        }`;

        return (
          <mark
            key={index}
            className={`highlight highlight--${part.label}`}
            title={title}
          >
            {part.text}
          </mark>
        );
      })}
    </div>
  );
}

export default function ResultPanel({ result }) {
  if (!result) {
    return (
      <section className="empty-state">
        <div className="empty-state__icon">◌</div>
        <h2>Результат появится здесь</h2>
        <p>
          Введите текст СМИ, фрагмент новости или аналитического материала,
          чтобы получить оценку по трём типам манипуляции.
        </p>
      </section>
    );
  }

  const labels = result.result?.labels || {};
  const detectedTypes = result.result?.detected_types || [];
  const spans = result.result?.spans || [];
  const text = result.text || "";

  return (
    <section className="result-panel">
      <div className="section-title">
        <span>Результат анализа</span>
        <small>запись #{result.id}</small>
      </div>

      <div className="detected-box">
        <div className="detected-box__label">Обнаруженные типы</div>
        {detectedTypes.length > 0 ? (
          <div className="chips">
            {detectedTypes.map((type) => (
              <span className="chip" key={type}>
                {TYPE_NAMES[type] || type}
              </span>
            ))}
          </div>
        ) : (
          <p>Выраженных признаков манипуляции не обнаружено.</p>
        )}
      </div>

      <div className="scores">
        {Object.entries(labels).map(([name, value]) => (
          <ScoreBar
            key={name}
            name={name}
            value={value}
            detected={detectedTypes.includes(name)}
          />
        ))}
      </div>

      <div className="highlight-section">
        <div className="section-title section-title--small">
          <span>Подсветка манипулятивных фрагментов</span>
          <small>{spans.length} фрагм.</small>
        </div>

        {spans.length > 0 ? (
          <>
            <div className="legend">
              <span className="legend-item legend-item--informational_semantic">
                Информационно-смысловая
              </span>
              <span className="legend-item legend-item--emotional_psychological">
                Эмоционально-психологическая
              </span>
              <span className="legend-item legend-item--rhetorical_linguistic">
                Семантическая
              </span>
            </div>

            <HighlightedText text={text} spans={spans} />
          </>
        ) : (
          <div className="no-spans">
            Span-модель не выделила отдельных манипулятивных фрагментов.
          </div>
        )}
      </div>

      {spans.length > 0 && (
        <div className="spans">
          <div className="section-title section-title--small">
            Найденные фрагменты
          </div>

          {spans.map((span, index) => (
            <div className="span-item" key={`${span.start}-${span.end}-${index}`}>
              <div className="span-item__text">“{span.text}”</div>
              <div className="span-item__meta">
                {TYPE_NAMES[span.label] || span.label} · позиции {span.start}–{span.end}
                {span.score ? ` · ${Math.round(span.score * 100)}%` : ""}
              </div>
            </div>
          ))}
        </div>
      )}
    </section>
  );
}