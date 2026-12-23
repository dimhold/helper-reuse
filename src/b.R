# Stage B (CRITERIA, "Analysis", Stage B), exploratory: logistic model of reuse with the 3 two-factor
# interactions of distance, hint and size, plus model, and a random intercept for family and instance.
# Falls back to a fixed effects glm when the mixed model fails; separation is reported, not hidden.
#   Rscript b.R results/b/sessions.csv results/b/glm.json
suppressMessages({library(lme4); library(jsonlite)})
args <- commandArgs(trailingOnly = TRUE)
d <- read.csv(args[1], stringsAsFactors = TRUE)
d <- d[d$invalid == "False", ]
d$reuse <- as.integer(d$outcome == "reuse")
for (k in c("D", "H", "Z")) d[[k]] <- relevel(factor(d[[k]]), ref = paste0(k, "0"))
f <- reuse ~ (D + H + Z)^2 + model
ctl <- glmerControl(optimizer = "bobyqa", optCtrl = list(maxfun = 2e5))
m <- tryCatch(glmer(update(f, . ~ . + (1 | family) + (1 | instance)), data = d, family = binomial,
                    control = ctl), error = function(e) e)
out <- list(n = nrow(d), r_version = R.version.string, lme4_version = as.character(packageVersion("lme4")))
if (inherits(m, "error")) {
  out$mixed_error <- conditionMessage(m)
} else {
  cf <- summary(m)$coefficients
  out$mixed <- list(coef = as.list(cf[, 1]), se = as.list(cf[, 2]), p = as.list(cf[, 4]),
                    singular = isSingular(m), warnings = m@optinfo$conv$lme4$messages)
  m0 <- glmer(update(reuse ~ D + H + Z + model, . ~ . + (1 | family) + (1 | instance)), data = d,
              family = binomial, control = ctl)
  a <- anova(m0, m)
  out$mixed$lrt_interactions <- list(chisq = a[["Chisq"]][2], df = a[["Df"]][2], p = a[["Pr(>Chisq)"]][2])
}
g <- glm(f, data = d, family = binomial)
cg <- summary(g)$coefficients
out$glm <- list(coef = as.list(cg[, 1]), se = as.list(cg[, 2]), p = as.list(cg[, 4]),
                converged = g$converged, max_abs_coef = max(abs(cg[, 1])))
write(toJSON(out, auto_unbox = TRUE, digits = 8, null = "null"), args[2])
print(out$mixed$lrt_interactions)
