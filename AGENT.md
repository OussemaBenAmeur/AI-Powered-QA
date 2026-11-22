You are an autonomous software engineering agent. Your task is to develop a **complete but simple university project** demonstrating the use of Artificial Intelligence in Software Testing and Validation.

You must also create a **short, professional PowerPoint presentation in French**.

## 1. Project Information

**Title:** Automatisation intelligente des tests logiciels avec Playwright et Ollama

- **School:** ENISo – École Nationale d'Ingénieurs de Sousse
- **Class:** IA3.1
- **Students:** Oussema Ben Ameur, Yacin Ben Kacem
- **Supervisor:** Agnès Ghorbel
- **Course:** Test et Validation Logicielle

## 2. Project Objective

Develop a simple AI-assisted software testing system that uses a locally running Large Language Model through Ollama to automatically generate functional tests for a web application.

Compare AI-generated tests with manually written Playwright tests to evaluate the advantages and limitations of AI-assisted software testing.

**Keep the project small, understandable, and easy to demonstrate.**

## 3. Application Under Test

Create a minimal web application using HTML, CSS, and JavaScript.

The application should include:
- Simulated user authentication.
- Product management (add, edit, delete).
- Product search.
- Basic form validation.

Use mock data or localStorage. No backend or database server is required.

## 4. AI-Powered Test Generation

Implement a Python script that:

1. Reads the application's functional requirements and relevant source code.
2. Sends them to a local LLM through Ollama.
3. Asks the model to generate executable Playwright tests in JavaScript.
4. Saves the generated tests to a dedicated directory.
5. Executes the generated tests using Playwright.
6. Collects the execution results.

Keep the AI pipeline simple. Avoid agent frameworks, fine-tuning, vector databases, and unnecessary dependencies.

Do not let the model modify the application source code.

## 5. Traditional Playwright Testing

Manually implement **10 functional tests**, including:

- Successful login.
- Invalid login.
- Adding a product.
- Editing a product.
- Deleting a product.
- Searching for a product.
- Validating required fields.
- Preventing invalid product prices.
- Testing empty search results.
- Checking logout functionality.

Generate approximately the same test scenarios using Ollama.

Ensure both approaches use identical requirements and comparable testing conditions.

## 6. Defect Detection Experiment

Introduce **3 intentional bugs** into a separate version of the application.

Examples:
- Accepting negative prices.
- Incorrect product filtering.
- Allowing login with an incorrect password.

Execute the manual and AI-generated test suites against both the original and defective versions.

Measure:
- Number of tests successfully generated.
- Test execution success rate on the correct application.
- Number of intentional bugs detected.
- Time required to create tests.
- Test execution time.

Clearly distinguish test failures caused by defects from failures caused by incorrect AI-generated test code.

## 7. Comparison and Results

Create a simple comparison table:

| Metric | Manual Playwright | Ollama + Playwright |
|---|---|---|
| Test creation time | Measured | Measured |
| Executable tests | Measured | Measured |
| Tests passing on correct app | Measured | Measured |
| Bugs detected | Measured | Measured |
| Execution time | Measured | Measured |

Do not invent measurements or experimental results.

If Ollama or another required tool is unavailable, implement everything possible and document the remaining execution steps.

## 8. Deliverables

Provide:
- Complete runnable web application.
- Manual Playwright test suite.
- AI test generation script.
- Generated tests when Ollama is available.
- Three intentional bugs for comparison.
- Results and comparison report in French.
- README with exact installation and execution commands.
- A short PowerPoint presentation (.pptx) in French.

Organize the project cleanly and keep dependencies minimal.

## 9. PowerPoint Presentation

Create a professional, visually attractive presentation containing **6–8 slides maximum**.

All slide content must be in **French**.

### Required slides

1. **Page de garde**
   - Project title
   - ENISo logo (find the official logo online)
   - Students: Oussema Ben Ameur and Yacin Ben Kacem
   - Class: IA3.1
   - Supervisor: Agnès Ghorbel
   - Module: Test et Validation Logicielle

2. **Contexte et problématique**
   - Importance of software testing
   - Challenges of manual test creation
   - How AI could help

3. **Objectifs du projet**
   - Automated test generation
   - Execution with Playwright
   - Comparison with traditional testing

4. **Architecture de la solution**
   - Simple visual diagram: requirements/source code → Ollama → generated tests → Playwright → results

5. **Réalisation et démonstration**
   - Application features
   - Screenshots of actual implementation
   - Example of generated tests

6. **Méthodologie de validation**
   - Manual vs AI-generated tests
   - Three intentionally introduced defects
   - Evaluation metrics

7. **Résultats expérimentaux**
   - Comparison table and charts using actual results
   - Key observations

8. **Conclusion et perspectives**
   - Benefits and limitations of AI-assisted testing
   - Possible improvements

### Presentation Requirements

- Use a modern, clean academic design.
- Include the official ENISo logo, not an invented one.
- Prefer diagrams, screenshots, and charts over long paragraphs.
- Avoid overcrowded slides.
- Use readable fonts and consistent colors.
- All measurements must come from real experiments.
- If experimental results are unavailable, explicitly indicate that they remain to be measured.

## 10. Course Materials — IMPORTANT

**I will provide the Software Testing and Validation course materials.**

Before finalizing the presentation:

1. Read the provided course materials carefully.
2. Identify relevant concepts, terminology, methods, and testing techniques.
3. Connect the project to the concepts actually taught in the course.
4. Use appropriate testing terminology in French.
5. Ensure the presentation demonstrates understanding of the subject, not just the AI technology.

Do not invent course content or claim that a concept was covered if it was not present in the provided materials.

If the materials have not yet been provided, complete the implementation and prepare the presentation structure, leaving course-specific refinements until the materials are available.

## 11. General Instructions

- Prioritize simplicity and correctness.
- Avoid overengineering.
- No Docker, Kubernetes, cloud services, CI/CD, or complex architectures.
- Prefer JavaScript, Python, Playwright, and Ollama.
- Use an appropriate locally available Ollama model.
- Write clean and understandable code.
- Test the application and scripts whenever possible.
- Never fabricate results or screenshots.
- Provide exact commands for reproducing the experiments.
- Complete the project autonomously, asking questions only when essential.

**Final goal:** Deliver a functional, easy-to-demonstrate university project, supported by a concise, academically relevant French presentation showing how local AI can assist software testing and validation.
