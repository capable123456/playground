const STORAGE_KEY = "nsmq-prep-arena-state";

const rounds = [
  {
    name: "Round One",
    coachNote: "Sharpen fundamentals for toss-up speed.",
  },
  {
    name: "Round Two",
    coachNote: "Push team coordination and board confidence.",
  },
  {
    name: "Round Three",
    coachNote: "Protect leads with precision and calm recall.",
  },
  {
    name: "Round Four",
    coachNote: "Finish strongly with high-pressure accuracy.",
  },
];

const teams = [
  { id: "achimota", name: "Achimota School" },
  { id: "presec", name: "PRESEC Legon" },
  { id: "wesley", name: "Wesley Girls" },
];

const questionBank = [
  {
    field: "Science",
    topic: "Chemistry",
    question: "What is the pH of a neutral solution at 25 degrees Celsius?",
    options: ["5", "6", "7", "8"],
    answer: 2,
    explanation: "A neutral aqueous solution at 25 degrees Celsius has pH 7.",
  },
  {
    field: "Science",
    topic: "Biology",
    question: "Which organ in humans is primarily responsible for filtering blood and producing urine?",
    options: ["Liver", "Kidney", "Pancreas", "Lung"],
    answer: 1,
    explanation: "The kidneys filter waste products from blood and form urine.",
  },
  {
    field: "Science",
    topic: "Physics",
    question: "Which quantity is equal to force multiplied by distance moved in the direction of the force?",
    options: ["Momentum", "Pressure", "Work", "Power"],
    answer: 2,
    explanation: "Work done is the product of force and displacement in the force direction.",
  },
  {
    field: "Biology",
    topic: "Photosynthesis",
    question: "In photosynthesis, which organelle contains chlorophyll for trapping light energy?",
    options: ["Nucleus", "Mitochondrion", "Chloroplast", "Ribosome"],
    answer: 2,
    explanation: "Chloroplasts contain chlorophyll and are the main site of photosynthesis in plant cells.",
  },
  {
    field: "Biology",
    topic: "Parts of the Cell",
    question: "Which part of the cell controls the activities of the cell and contains genetic material?",
    options: ["Cell membrane", "Nucleus", "Vacuole", "Cytoplasm"],
    answer: 1,
    explanation: "The nucleus controls cell activities and stores the genetic material.",
  },
  {
    field: "Biology",
    topic: "Respiration in Plants",
    question: "Which gas is taken in by plants for respiration?",
    options: ["Nitrogen", "Hydrogen", "Oxygen", "Helium"],
    answer: 2,
    explanation: "Plants respire by taking in oxygen and releasing carbon dioxide.",
  },
  {
    field: "Biology",
    topic: "Mendel's Law of Inheritance",
    question: "Which Mendelian law states that two alleles of a trait separate during gamete formation?",
    options: ["Law of dominance", "Law of segregation", "Law of use and disuse", "Law of linkage"],
    answer: 1,
    explanation: "The law of segregation states that allele pairs separate during gamete formation.",
  },
  {
    field: "Mathematics",
    topic: "Algebra",
    question: "If 2x + 9 = 21, what is the value of x?",
    options: ["4", "5", "6", "7"],
    answer: 2,
    explanation: "Subtract 9 from both sides to get 12, then divide by 2. x = 6.",
  },
  {
    field: "Mathematics",
    topic: "Geometry",
    question: "What is the sum of the interior angles of a triangle?",
    options: ["90 degrees", "180 degrees", "270 degrees", "360 degrees"],
    answer: 1,
    explanation: "The interior angles of any triangle add up to 180 degrees.",
  },
  {
    field: "Mathematics",
    topic: "Indices",
    question: "Evaluate 2^3 x 2^2.",
    options: ["8", "16", "32", "64"],
    answer: 2,
    explanation: "When multiplying like bases, add the powers: 2^(3 + 2) = 2^5 = 32.",
  },
];

const defaultState = {
  currentRound: rounds[0].name,
  currentField: "Science",
  currentQuestionIndex: 0,
  answered: 0,
  correct: 0,
  scores: {
    achimota: 0,
    presec: 0,
    wesley: 0,
  },
};

function loadState() {
  const raw = localStorage.getItem(STORAGE_KEY);
  if (!raw) {
    return structuredClone(defaultState);
  }

  try {
    return { ...structuredClone(defaultState), ...JSON.parse(raw) };
  } catch {
    return structuredClone(defaultState);
  }
}

function saveState() {
  localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
}

function availableQuestions() {
  return questionBank.filter((item) => item.field === state.currentField);
}

function currentQuestion() {
  const questions = availableQuestions();
  const safeIndex = state.currentQuestionIndex % questions.length;
  return questions[safeIndex];
}

function renderRoundOptions() {
  roundSelect.innerHTML = rounds
    .map((round) => `<option value="${round.name}">${round.name}</option>`)
    .join("");
  roundSelect.value = state.currentRound;
  fieldSelect.value = state.currentField;
}

function renderTeamOptions() {
  teamSelect.innerHTML = teams
    .map((team) => `<option value="${team.id}">${team.name}</option>`)
    .join("");
}

function leaderName() {
  const leader = teams.reduce((best, team) => {
    if (state.scores[team.id] > state.scores[best.id]) {
      return team;
    }
    return best;
  }, teams[0]);
  return leader.name;
}

function renderScoreboard() {
  teamGrid.innerHTML = teams
    .map((team) => {
      const score = state.scores[team.id];
      return `
        <article class="team-card">
          <h3 class="team-name">${team.name}</h3>
          <div class="team-score">${score}</div>
          <div class="team-meta">
            <span>${score >= 0 ? "In contest" : "Recovering"}</span>
            <span>${score === Math.max(...Object.values(state.scores)) ? "Leading pace" : "Chasing lead"}</span>
          </div>
        </article>
      `;
    })
    .join("");

  answeredPill.textContent = `${state.answered} questions answered`;
  currentRoundEl.textContent = state.currentRound;
  currentFieldEl.textContent = state.currentField;
  leadingTeamEl.textContent = leaderName();

  const roundInfo = rounds.find((item) => item.name === state.currentRound);
  coachFocus.textContent = roundInfo ? roundInfo.coachNote : rounds[0].coachNote;
}

function renderQuestion() {
  const question = currentQuestion();
  questionField.textContent = question.field;
  questionTopic.textContent = question.topic;
  questionText.textContent = question.question;
  questionFeedback.textContent = "";

  questionOptions.innerHTML = question.options
    .map(
      (option, index) => `
        <button class="quiz-option" type="button" data-index="${index}">
          ${String.fromCharCode(65 + index)}. ${option}
        </button>
      `
    )
    .join("");
}

function applyScore(teamId, delta) {
  state.scores[teamId] += delta;
  saveState();
  renderScoreboard();
}

function nextQuestion() {
  const questions = availableQuestions();
  state.currentQuestionIndex = (state.currentQuestionIndex + 1) % questions.length;
  saveState();
  renderQuestion();
}

function handleQuestionAnswer(event) {
  const button = event.target.closest(".quiz-option");
  if (!button) {
    return;
  }

  const selected = Number(button.dataset.index);
  const question = currentQuestion();
  const options = [...questionOptions.querySelectorAll(".quiz-option")];

  options.forEach((option, index) => {
    option.disabled = true;
    if (index === question.answer) {
      option.classList.add("correct");
    } else if (index === selected) {
      option.classList.add("wrong");
    }
  });

  state.answered += 1;
  if (selected === question.answer) {
    state.correct += 1;
    questionFeedback.textContent = `Correct. ${question.explanation}`;
  } else {
    questionFeedback.textContent = `Incorrect. ${question.explanation}`;
  }

  saveState();
  renderScoreboard();
}

function handleScoreSubmit(event) {
  event.preventDefault();
  applyScore(teamSelect.value, Number(pointsSelect.value));
}

function handleRoundChange() {
  state.currentRound = roundSelect.value;
  saveState();
  renderScoreboard();
}

function handleFieldChange() {
  state.currentField = fieldSelect.value;
  state.currentQuestionIndex = 0;
  saveState();
  renderScoreboard();
  renderQuestion();
}

function resetContest() {
  state.scores = { achimota: 0, presec: 0, wesley: 0 };
  state.answered = 0;
  state.correct = 0;
  state.currentQuestionIndex = 0;
  saveState();
  renderScoreboard();
  renderQuestion();
}

const state = loadState();

const teamGrid = document.getElementById("team-grid");
const answeredPill = document.getElementById("answered-pill");
const currentRoundEl = document.getElementById("current-round");
const currentFieldEl = document.getElementById("current-field");
const leadingTeamEl = document.getElementById("leading-team");
const coachFocus = document.getElementById("coach-focus");
const roundSelect = document.getElementById("round-select");
const fieldSelect = document.getElementById("field-select");
const questionField = document.getElementById("question-field");
const questionTopic = document.getElementById("question-topic");
const questionText = document.getElementById("question-text");
const questionOptions = document.getElementById("question-options");
const questionFeedback = document.getElementById("question-feedback");
const scoreForm = document.getElementById("score-form");
const teamSelect = document.getElementById("team-select");
const pointsSelect = document.getElementById("points-select");

document.getElementById("new-question").addEventListener("click", nextQuestion);
document.getElementById("jump-scoreboard").addEventListener("click", () => {
  document.getElementById("scoreboard").scrollIntoView({ behavior: "smooth", block: "start" });
});
document.getElementById("reset-scores").addEventListener("click", resetContest);

questionOptions.addEventListener("click", handleQuestionAnswer);
scoreForm.addEventListener("submit", handleScoreSubmit);
roundSelect.addEventListener("change", handleRoundChange);
fieldSelect.addEventListener("change", handleFieldChange);

renderRoundOptions();
renderTeamOptions();
renderScoreboard();
renderQuestion();
