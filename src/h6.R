# H6 (CRITERIA, "Analysis"): reuse ~ condition + model + (1 | family) + (1 | instance),
# likelihood ratio test for model against the same model without it. Valid sessions only.
#   Rscript h6.R results/a/sessions.csv results/a/h6.json
suppressMessages({library(lme4); library(jsonlite)})
args <- commandArgs(trailingOnly = TRUE)
d <- read.csv(args[1], stringsAsFactors = TRUE)
d <- d[d$invalid == "False", ]
d$reuse <- as.integer(d$outcome == "reuse")
d$cond_name <- relevel(factor(d$cond_name), ref = "base")
ctl <- glmerControl(optimizer = "bobyqa", optCtrl = list(maxfun = 2e5))
m1 <- glmer(reuse ~ cond_name + model + (1 | family) + (1 | instance), data = d, family = binomial, control = ctl)
m0 <- glmer(reuse ~ cond_name + (1 | family) + (1 | instance), data = d, family = binomial, control = ctl)
a <- anova(m0, m1)
out <- list(p_lrt = a[["Pr(>Chisq)"]][2], chisq = a[["Chisq"]][2], df = a[["Df"]][2],
            n = nrow(d), model_coef = as.list(fixef(m1)[grep("^model", names(fixef(m1)))]),
            singular_m1 = isSingular(m1), warnings_m1 = m1@optinfo$conv$lme4$messages,
            r_version = R.version.string, lme4_version = as.character(packageVersion("lme4")))
write(toJSON(out, auto_unbox = TRUE, digits = 8, null = "null"), args[2])
print(a)
