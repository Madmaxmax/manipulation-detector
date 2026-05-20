import { useEffect, useMemo, useState } from "react";
import { analyzeText, getHistory } from "./api.js";
import ResultPanel from "./components/ResultPanel.jsx";
import HistoryPanel from "./components/HistoryPanel.jsx";

const SAMPLE_TEXT = "Они скрывают правду, а опасность уже очевидна. Каждый должен понять, что другого выбора просто нет.";

export default function App() {
  const [text, setText] = useState("");
  const [currentResult, setCurrentResult] = useState(null);
  const [history, setHistory] = useState([]);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [error, setError] = useState("");

  const charsCount = useMemo(() => [...text].length, [text]);

  async function loadHistory() {
    try {
      const items = await getHistory(20);
      setHistory(items);
    } catch (err) {
      console.error(err);
    }
  }

  useEffect(() => {
    loadHistory();
  }, []);

  async function handleSubmit(event) {
    event.preventDefault();
    setError("");

    const normalized = text.trim();
    if (!normalized) {
      setError("Введите текст для анализа.");
      return;
    }

    if ([...normalized].length > 10000) {
      setError("Текст слишком длинный. Максимум 10000 символов.");
      return;
    }

    setIsAnalyzing(true);

    try {
      const result = await analyzeText(normalized);
      setCurrentResult(result);
      setText("");
      await loadHistory();
    } catch (err) {
      setError(err.message);
    } finally {
      setIsAnalyzing(false);
    }
  }

  function insertSample() {
    setText(SAMPLE_TEXT);
    setError("");
  }

  return (
    <div className="app">
      <div className="background-glow background-glow--one" />
      <div className="background-glow background-glow--two" />

      <header className="hero">
        <h1>Обнаружение манипулятивных текстов</h1>
        <p>
          Сервис для проверки русскоязычных текстов СМИ по трём группам:
          информационно-смысловой, эмоционально-психологической и
          семантической манипуляции.
        </p>
      </header>

      <main className="layout">
        <section className="workspace">
          <form className="analyze-card" onSubmit={handleSubmit}>
            <div className="analyze-card__header">
              <div>
                <h2>Текст для анализа</h2>
                <p>Вставьте новостной фрагмент или другой медиатекст.</p>
              </div>
              <button type="button" className="ghost-button" onClick={insertSample}>
                пример
              </button>
            </div>

            <textarea
              value={text}
              onChange={(event) => setText(event.target.value)}
              placeholder="Введите текст..."
              rows={10}
            />

            <div className="form-footer">
              <span className={charsCount > 10000 ? "counter counter--danger" : "counter"}>
                {charsCount}/10000
              </span>

              <button className="primary-button" type="submit" disabled={isAnalyzing}>
                {isAnalyzing ? "Анализ выполняется..." : "Проверить текст"}
              </button>
            </div>

            {error && <div className="error-box">{error}</div>}
          </form>

          <ResultPanel result={currentResult} />
        </section>

        <HistoryPanel items={history} onSelect={setCurrentResult} />
      </main>
    </div>
  );
}
