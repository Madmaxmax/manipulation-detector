const LABELS = {
  informational_semantic: "Информационно-смысловая",
  emotional_psychological: "Эмоционально-психологическая",
  rhetorical_linguistic: "Семантическая",
};

const DESCRIPTIONS = {
  informational_semantic: "выборочная подача фактов, смещение смысла, подмена позиции",
  emotional_psychological: "давление на эмоции, тревогу, страх, надежду или чувство большинства",
  rhetorical_linguistic: "оценочная лексика, ярлыки, усилители, риторические конструкции",
};

export default function ScoreBar({ name, value, detected }) {
  const percent = Math.round((value || 0) * 100);

  return (
    <div className={`score-card ${detected ? "score-card--active" : ""}`}>
      <div className="score-card__header">
        <div>
          <div className="score-card__title">{LABELS[name] || name}</div>
          <div className="score-card__description">{DESCRIPTIONS[name] || ""}</div>
        </div>
        <div className="score-card__value">{percent}%</div>
      </div>

      <div className="score-bar">
        <div className="score-bar__fill" style={{ width: `${percent}%` }} />
      </div>

      <div className="score-card__status">
        {detected ? "Обнаружены признаки" : "Ниже порога обнаружения"}
      </div>
    </div>
  );
}
