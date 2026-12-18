# RTM Submission Checklist

| RTM requirement | Project evidence | Status |
|---|---|---|
| Select a suggested/approved topic | Secure File Sharing System, suggested topic no. 3 | Draft selected; lecturer approval still required |
| Identify threats and security requirements | `docs/THREAT_MODEL.md` | Complete |
| Design architecture and select algorithms | `docs/ARCHITECTURE.md`, Fig. 1 and Table I in paper | Complete |
| Implement executable source code | `src/secure_share/` and CLI | Complete |
| Include dependency manifest | `requirements.txt`, `pyproject.toml` | Complete |
| Functional and negative testing | `tests/`, `docs/TEST_PLAN.md`, `results/test_results.txt` | 10/10 passed |
| Performance evaluation and evidence | `benchmarks/`, `results/benchmark.json`, `results/benchmark_summary.md` | Complete for 1 KiB, 100 KiB, 1 MiB on recorded environment |
| README / user manual | `README.md` | Complete; review before submission |
| Architecture diagram | Fig. 1 in the paper and `docs/ARCHITECTURE.md` | Complete |
| Four-page conference paper, English | `paper/Secure_File_Sharing_Conference_Paper.pdf` | Four pages |
| At least 8 references | References [1]-[8] in paper | Complete |
| GitHub repository URL | Must be created by student and inserted in the submission portal | Not yet complete |
| Final version tag / commit hash | Local Git tag `v1.0.0` (after project is committed) | To be populated after commit |
| Student name and ID | Name is included; NIM is `[INSERT STUDENT ID / NIM]` | NIM required |
| AI assistance disclosure | Included in README and paper reproducibility note | Complete; student must confirm accurate disclosure |

## Before upload
1. Replace `[INSERT STUDENT ID / NIM]` in the paper and README.
2. Confirm the topic with the lecturer because the RTM states that topics are subject to approval.
3. Review and understand the source code, reproduce tests and benchmarks, and ensure the submitted version is the one uploaded to GitHub.
4. Create/push the GitHub repository, verify lecturer access, and add the URL and commit/tag to the SPADA submission information.
5. Do not upload private keys, passphrases, tokens, or real personal data.
