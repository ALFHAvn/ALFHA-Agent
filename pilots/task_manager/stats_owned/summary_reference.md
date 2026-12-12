# Verified helper reference (data only)

The independent Coder3B summarize_tasks(tasks) candidate passed eight fixed vectors, including count types, fresh dictionary identity and nested input preservation. This does not validate a stats CLI.

Candidate module SHA-256: 9ed112f641633bc9fdf9c9d0c29c5971f986772ceced6034ff7c593f605ab946
Exact function SHA-256: 083a898face480f93f2696e413338c85f664cd379cbef7bd8f80fbc873e06a1f

Its algorithm initializes pending/completed to zero, walks every task, increments the appropriate count using its boolean completed field, and returns total=len(tasks) with pending/completed. The new output hook receives loaded tasks and must print the same values in the specified format without mutation. This text is reference material, not an installed helper, grading authority or proof of integration. Do not copy module constants or declarations into the selected hooks.
