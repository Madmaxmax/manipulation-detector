const TYPE_NAMES = {
  informational_semantic: "Инф.-смысл.",
  emotional_psychological: "Эмоц.-псих.",
  rhetorical_linguistic: "Ритор.-лингв.",
  manipulation: "Манипулятивный фрагмент",
};

function formatDate(value) {
  if (!value) return "";
  return new Intl.DateTimeFormat("ru-RU", {
    day: "2-digit",
    month: "2-digit",
    year: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  }).format(new Date(value));
}

export default function HistoryPanel({ items, onSelect }) {
  return (
    <aside className="history-panel">
      <div className="history-panel__header">
        <h2>История</h2>
        <span>{items.length}</span>
      </div>

      {items.length === 0 ? (
        <p className="history-panel__empty">Пока нет сохранённых проверок.</p>
      ) : (
        <div className="history-list">
          {items.map((item) => {
            const detected = item.result?.detected_types || [];
            return (
              <button
                className="history-item"
                key={item.id}
                onClick={() => onSelect(item)}
              >
                <div className="history-item__top">
                  <strong>#{item.id}</strong>
                  <span>{formatDate(item.created_at)}</span>
                </div>

                <div className="history-item__text">
                  {item.text}
                </div>

                <div className="history-item__chips">
                  {detected.length > 0 ? (
                    detected.map((type) => (
                      <span key={type}>{TYPE_NAMES[type] || type}</span>
                    ))
                  ) : (
                    <span>без явных признаков</span>
                  )}
                </div>
              </button>
            );
          })}
        </div>
      )}
    </aside>
  );
}
