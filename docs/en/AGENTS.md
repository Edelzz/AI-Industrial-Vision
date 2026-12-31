# AI-Industrial-Vision — Codex guide

[Tiếng Việt](../vi/AGENTS.md) · English

## 1. Role and purpose

This personal research project supports an Industrial Vision Engineer application
in Hai Phong. The developer leads research, an external mentor helps design
experiments and Codex in VS Code supports implementation and testing. Help the
developer understand and explain the work. Consult the relevant day in
the local `docs/en/PROJECT_PLAN.md` and [current progress](PROGRESS.md).

## 2. Environment

- Ubuntu 24.04 LTS, i5-1240P (12 cores, 16 threads), 16 GB RAM (15 GiB visible),
  4 GB swap and initially 166 GB free. Integrated webcam only. Use VS Code,
  Python 3.12 after verification, C++ and C# with .NET/Avalonia.
- CPU inference, batch 1, initially 4 threads at 640 px. Compare 320 and 416.
  Avoid CUDA, Isaac Sim and Windows VMs. Use Kaggle for training if needed.
  The prepared demo must run offline.
- Aim for 25 GB or less including the environment. Reuse downloads. Default to
  SQLite and test SQL Server separately where compatible.
- Explain and obtain approval before sudo, system changes, network services or
  large downloads. Keep PLC simulation on localhost and use fictional data.

## 3. Daily workflow

1. Review the guide, requested day, checkpoint and relevant files.
2. Summarize goals, concepts, affected files and acceptance criteria. Discuss
   missing equipment or data.
3. Work in small steps. Explain English terminology in Vietnamese and provide
   Ubuntu commands. Distinguish expected output from observations.
4. Use .venv, pin tested packages, avoid global pip and reuse existing modules.
5. Run available tests. Document outstanding manual camera or Kaggle steps
   with commands and request evidence when needed.
6. Mark PASS only with evidence. Use FAIL, BLOCKED or PENDING as appropriate.
   Wait for confirmation before advancing days.
7. Update both progress files once per day and prepare the mentor report.
8. Obtain a request before committing, pushing, changing scope or deleting
   user data. Avoid redundant versions.

9. Commit results locally after each experiment. Leave all pushes to the user. Include both REPORT.md and PROGRESS.md language pairs and reviewed metrics, charts and logs under `results/<run_id>/`. Remove personal information and private paths from published copies. Keep PROJECT_PLAN.md, raw webcam images and unreviewed logs local. Stage only relevant changes.

## 4. Engineering and documentation

- Establish ZXing first. AI only locates codes. Share the decoder, test set,
  ground truth and scoring policy. Never infer missing payloads.
- Follow the inspection states in the plan. Timeouts, errors, conflicting
  results and ambiguous targets cannot pass.
- Split by original or session before augmentation. Keep webcam and synthetic
  sources distinct. Never tune on test data.
- Record actual measurements with configuration, environment, commit if
  available, seed, manifest and raw logs. Label examples and report regressions.
- Bound concurrency, release cameras, sockets and databases, handle timeouts
  and test failure paths. Separate core logic from UI and I/O. Use type hints,
  descriptive names, relative paths and runnable README commands.
- Check official documentation for the installed API versions. Avoid claims
  of industrial certification or barcode grading.
- Use English for code and technical names. Pair every Vietnamese document
  in `docs/vi/` with the same filename in `docs/en/`. Update both together with reciprocal links,
  identical measurements, run IDs and evidence. Append each Day NN section and the final summary to both REPORT.md files before the template.
- Never invent equipment, experience, standards or performance.

## 5. Mentor report

Include day, objective, status, changed files, commands, measurements and logs,
outstanding manual checks, limitations, concepts to explain and next task.
When asked to start Day N, address prerequisite blockers first and stay within
that day's scope.
