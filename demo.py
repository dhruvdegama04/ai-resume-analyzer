resume="Python developer with HTMl CSS SQL and Django basics"
job="Lokking for python developer with Django SQL and Git"
ignore={"and","with","for","a","the","in","of","to","lokking"}

resume_words=set(resume.lower().split())-ignore
job_words=set(job.lower().split())-ignore

common=resume_words & job_words
missing=job_words-resume_words

print("Matching :",common)
print("Missing :",missing)
