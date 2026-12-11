# Use of generative AI

This file describes how each team member used generative AI tools in this
project, following the DSCI 522 generative AI policy and our
[CONTRIBUTING guidelines](CONTRIBUTING.md#use-of-generative-ai). Each section
covers that member's use of AI across the whole project, including every
milestone. Members who did not use generative AI say so in their section.

All team members are responsible for the correctness and quality of the work
in this repository, including any part produced with AI assistance.

## Team members

### Rohan Chakkadath

**Tools and models**

- Claude (Anthropic), used through the Claude app, with the Claude Opus 5.5
  model.

**What it was used for**

- *Planning:* splitting the work for Milestones 1, 3 and 4, going through the
  Part B steps in Milestone 2, and checking what was left before each
  submission.
- *Drafting:* initial versions of `CONTRIBUTING.md`, `LICENSE.md`, the data
  download, cleaning and split code, and the Methods: Data text, which I then
  tested and edited. Claude also flagged a leaky oxygen column and a
  duplicated expedition ID.
- *Milestone 4:* drafting `src/success_rate_by_group.py` and its tests, my
  peer review fixes and the CHANGELOG entries. I made the edits and ran the
  tests and `make all` myself.
- *Docker and troubleshooting:* assisted in setting up Docker Hub, the
  secrets and the publish workflow; fixing the Windows render error;
  connecting Positron to the container.
- *Reviewing:* checking my work and teammates' pull requests against the
  milestone requirements.
- *Testing:* guiding the Mac and Windows fresh-clone tests in Milestone 3,
  which I ran myself.
- *Git and GitHub:* drafting issue, pull request and review texts, and
  guiding the repository rename. I did all GitHub actions myself.

I reviewed all AI-assisted code and text, and I am able to explain it.

**Instructions given to the tool**

I did not use an instruction file.

**Example prompts** (paraphrased)

- "Help me divide the work evenly and give me a route map to get started."
- "Help me review my data tasks: download, join, drop the leaky columns,
  and do a grouped train/test split by expedition."
- "Check the milestone requirements and see if we have met everything."
- "Give me Milestone 3 as 4 splits, I'll let members choose."
- "Grammar check. Flag inconsistent punctuation."

### Harshil Sharma

**Tools and models**

- Claude Code (Anthropic), used through the Claude Code extension for VS Code,
  with the Claude Opus 5.5 model (`claude-opus-5-5`) and, for part of
  Milestone 1, Claude Sonnet 5.5 (`claude-sonnet-5-5`).

**What it was used for**

- *Understanding the requirements:* summarising the milestone instructions,
  comparing our repository with the course's example project, and checking
  what was still missing before each submission.
- *Analysis and report (Milestone 1):* generating initial versions of the Introduction and
  the exploratory data analysis code and text, and refining the figures. I
  reviewed the rendered report and checked every figure before committing.
- *Data validation (Milestone 3):* drafting the pandera checks in
  `scripts/validate_data.py`, moving `check_csv_file` into `src/`, and drafting
  its tests. I ran the tests and the pipeline myself.
- *Report (Milestones 3 and 4):* drafting the inline values that replace
  typed numbers in the validation paragraph, the table of contents setting, and
  publishing the rendered report to `docs/` for GitHub Pages. I rendered the
  report and checked the numbers against the tables myself.
- *References:* asking Claude to format the BibTeX entries for pandas,
  pandera and Quarto. I confirmed that each source exists and supports the
  statement it is cited for.
- *Proofreading:* checking the rendered report and teammates' sections for
  errors and inconsistencies.
- *Git and GitHub:* drafting issue text, pull request descriptions and
  commands. I reviewed and edited the text, opened
  the issues and pull requests and submitted the reviews myself.

I reviewed all AI-assisted code and text, and I am able to explain it.

**Instructions given to the tool**

I did not use a project instruction file.

**Example prompts** (paraphrased)

- "Compare our repository with the example project and outline how we should
  structure the analysis and split the work."
- "Build exploratory figures on the training set and explain what each one
  shows about summit success."
- "Fix the year axis formatting and move the legend so it is fully visible."

### Evan Pai

**Tools and models**

- Claude Code (Anthropic), with the Claude Opus 5.5 model
  (`claude-opus-5-5`), used through the Claude Code extension for VS Code.

**What it was used for**

- *Understanding the requirements:* summarising the milestone instructions and
  the course policies, and checking the repository against the requirements
  before submission.
- *Computational environment:* setting up and testing the project's
  environment, and checking that the report renders from a fresh copy of the
  repository by following our instructions exactly.
- *Analysis and report:* drafting code and text for the parts of the analysis I
  was responsible for, following the plan agreed by the team, including
  scripts, the Makefile, and functions with their tests. After each step, the
  tests and the whole analysis were run in the container, the report was
  rendered, and the numbers in the text were checked against the tables and
  figures.
- *Documentation:* drafting parts of the project documentation, and testing the
  steps it describes before committing.
- *References:* confirming that the references I added exist and support the
  statements they are cited for.
- *Git and GitHub workflow:* explaining branches, pull requests and code
  review, and creating local commits on my feature branches, with me as the
  author, after I reviewed the changes.
- *Reviewing:* checking teammates' pull requests by running their branches in
  a temporary local copy of the repository, and checking the repository
  against the peer review comments we received.
- *Issues and pull requests:* drafting the wording of issues, pull request
  descriptions, review comments and replies to peer reviewers. I reviewed and
  edited the text, and opened the issues and pull requests, submitted the
  reviews and posted the replies myself.

I reviewed all AI-assisted code and text, and I am able to explain it.

**Actions the tool took on GitHub**

None that changed anything on GitHub. On my computer, Claude Code created
branches and local commits, which I reviewed before pushing them myself. It
also ran read-only commands to check the state of the project: `git fetch`,
and `gh` commands that list or view issues, pull requests and the peer review
thread. It never pushed, and never opened, edited, commented on, reviewed,
closed or merged an issue or pull request.

**Instructions given to the tool**

I did not use a project-specific instruction file. Claude Code also read my
personal global settings file (`~/.claude/CLAUDE.md`), which applies to all of
my projects. It is not committed here because it contains personal contact
details.

**Example prompts** (originally in Chinese, translated)

- "Summarise what we need to do for this milestone."
- "Create the environment files and set them up, check that everything works
  and tell me what you did. Don't push yet."
- "Tell me the complete steps for the modelling part, starting from the
  issues."
- "Write the modelling part. Check the implementation, and make the commits on
  a new branch."
- "Check what is still missing for this milestone and what needs to wait for my
  teammates."
- "Split my part into three issues and break the work down step by step so
  that I can follow it."
- "Review my teammate's pull request and check that it runs."

### Laith Saeed

**Tools and models**

- Claude Code (Anthropic), used in the terminal (command-line version), with
  the Claude Opus 5.5 model (`claude-opus-5-5`).
- Claude (Anthropic), used in the browser at claude.ai, for the Docker work in
  Milestone 2.
- Claude (Anthropic), used in the browser at claude.ai with the Claude Opus 5.5
  model, for Milestones 3 and 4.

**What it was used for**

- *Understanding the project:* comparing our repository with the course's
  example project, summarising the Milestone 1 instructions, and checking
  which requirements were still missing.
- *Tutoring:* explaining how Quarto documents run Python code, how to run the
  report chunk by chunk in Positron, what each code chunk in the report does,
  and how GitHub issues, branches and pull requests fit together.
- *Reviewing teammates' work:* rendering the report from the modelling
  branches to check that it ran without errors before I reviewed and merged
  PRs #11, #13, #15 and #17, and pointing out wording that breaks the
  milestone writing rules.
- *Proofreading and formatting:* fixing spelling, spacing and formatting
  errors in the team contract, and rewording the sections I asked to change.
  I reviewed every change before submitting the contract.
- *README:* drafting the structure and factual sections of the README (setup
  and render commands, dependencies, licenses), and correcting the grammar of
  the Summary and AI use statement I wrote.
- *Docker environment (Milestone 2):* help with writing the `Dockerfile`,
  pinning the Python version and packages, and setting up
  `docker-compose.yml`. I built and tested the environment and made the
  commits myself.
- *Git and this file (Milestone 2):* explaining how to update my local `main`
  and start a new branch, and editing my section of this file.
- *Data scripts (Milestone 3):* Claude drafted `clean_split_data.py`. I wrote
  `download_data.py` myself, tested both scripts, and made the commits.
- *Model function and tests (Milestone 4):* Claude drafted
  `src/readable_name.py`, guided me through writing its tests and later added
  the edge case and error tests, and set out the changes to
  `fit_evaluate_model.py` and the Makefile. I made the edits and ran the tests
  and `make all` myself.
- *Report and peer review fixes (Milestone 4):* Claude drafted the inline
  values that replace the typed numbers in the report, the Table 1 wording and
  the `min_frequency` paragraph for Migs's peer review points, and the
  CHANGELOG entries. It also ran our pipeline in its own workspace and checked
  my rendered report against the results tables. I reviewed every change and
  rendered the report myself.
- *Writing (Milestones 3 and 4):* drafts of my pull request descriptions,
  issue notes and review replies, which I edited before posting.

**Actions the tool took on GitHub**

None. I opened all of my issues and pull requests, and reviewed, approved and
merged pull requests myself. Claude Code only ran read-only git commands on my
computer (such as `git status`, `git log` and `git fetch`) and once made a
temporary local copy of the repository to test that the report renders. In
Milestones 3 and 4, Claude at claude.ai made read-only copies of our public
repository in its own workspace to run the pipeline and check my changes, and
read public pages and pull request details of our repository. It never pushed,
commented or took any other action on GitHub.

I reviewed all AI-assisted work, and I am able to explain it.

**Instructions given to the tool**

I did not use a project instruction file. I set up local Claude Code settings
on my computer (not committed) that block it from running any git command
that changes the repository and from using the GitHub command line tool.

**Example prompts**

- "I need your help to not only make sure our project is good to submit but
  also to explain the various code chunks to me."
- "Go through the contract fixing any spacing or typos you see please."
- "I am giving you permission to run git commands to view only. I don't want
  you making any commits, deleting any branches etc."
- "Take a look at the README.md. Please don't nitpick, just ensure it's
  grammatically accurate and call out major issues."
- "How do I pin dependencies?"
- "I have never worked with Docker before guide me on steps for portion A of Milestone 2."
- "Where do we write the tests?"
- "I need help with the last error case. How would I say that it doesn't have
  any two underscores?"
- "I thought season was supposed to return summer."
- "Why can't we do both issues in one PR?"
- "Please check GitHub to make sure that the recent PR is merged properly and
  that we're good to pull."
