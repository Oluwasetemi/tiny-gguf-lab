// Instant-feedback multiple-choice questions for the workshop lessons.
// Markup:
//   <form class="quiz" data-answer="b" data-why="Explanation shown after the right answer.">
//     <fieldset><legend>Question</legend>
//       <label><input type="radio" name="q1" value="a"> Option</label> ...
//     </fieldset>
//     <p class="feedback" aria-live="polite"></p>
//   </form>
// Keep options the same length so their wording gives nothing away, and vary where the answer sits.
document.querySelectorAll("form.quiz").forEach((form) => {
  const feedback = form.querySelector(".feedback");
  form.addEventListener("submit", (e) => e.preventDefault());
  form.addEventListener("change", (e) => {
    if (e.target.type !== "radio") return;
    const right = e.target.value === form.dataset.answer;
    form.querySelectorAll("label").forEach((l) => l.classList.remove("right", "wrong"));
    e.target.closest("label").classList.add(right ? "right" : "wrong");
    feedback.className = "feedback " + (right ? "right" : "wrong");
    feedback.innerHTML = "";
    const verdict = document.createElement("strong");
    verdict.textContent = right ? "Correct. " : "Not quite. Try another. ";
    feedback.append(verdict, right ? form.dataset.why : "");
  });
});
