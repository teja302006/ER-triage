import numpy as np
from scipy.stats import norm
import numpy.linalg as la


def gaussian(x, mu, sigma):
    return norm.pdf(x, loc=mu, scale=sigma)


def classify_severity(age, symptom_score, vitals=None):
    # Simple Bayesian classifier with hand-crafted priors and likelihoods
    priors = {'Critical': 0.10, 'Moderate': 0.30, 'Low': 0.60}
    # Likelihoods based on symptom score modeled as Gaussian per class
    lik = {}
    class_params = {'Critical':(9,1.5),'Moderate':(5,1.5),'Low':(2,1.5)}
    for cls,(mu,sigma) in class_params.items():
        p_sym = gaussian(symptom_score, mu, sigma)
        # age factor: older patients slightly higher risk
        age_factor = 1.2 if age >= 65 and cls=='Critical' else 1.0
        lik[cls] = p_sym * age_factor

    # Combine via Bayes
    post = {}
    total = 0.0
    for cls in priors:
        post[cls] = priors[cls] * lik.get(cls, 1e-6)
        total += post[cls]
    if total <= 0:
        # fallback uniform
        return {k:1/3 for k in priors}
    for k in post:
        post[k] = post[k]/total
    return post


def simulate_arrivals(lambda_rate=2.0, duration=60):
    # Poisson arrivals per time unit (e.g., per hour)
    # returns number of arrivals in given duration
    return np.random.poisson(lambda_rate * (duration/60.0))


def simulate_service_times(mu=3.0, n=100):
    # Exponential service times with rate mu
    return np.random.exponential(1.0/mu, size=n)


def system_metrics_mm1(arrival_rate=2.0, service_rate=3.0):
    # M/M/1 queue formulas
    rho = arrival_rate/service_rate
    if rho >= 1:
        return {'rho':rho,'L':np.inf,'Lq':np.inf,'W':np.inf,'Wq':np.inf}
    L = rho/(1-rho)
    Lq = rho**2/(1-rho)
    W = L/arrival_rate
    Wq = Lq/arrival_rate
    return {'rho':rho,'L':L,'Lq':Lq,'W':W,'Wq':Wq}


def markov_model(P, steps=10, states=None):
    # P: transition matrix (list of lists)
    A = np.array(P)
    n = A.shape[0]
    if states is None:
        states = [f'S{i}' for i in range(n)]
    dist = np.zeros((steps+1, n))
    # start in Moderate (middle) if exists
    start = n//2
    dist[0,start] = 1.0
    for t in range(1, steps+1):
        dist[t] = dist[t-1].dot(A)
    # return as list of dicts
    out = []
    for t in range(steps+1):
        out.append({states[i]: float(dist[t,i]) for i in range(n)})
    return out


def matrix_analysis(mat):
    M = np.array(mat)
    eigvals, eigvecs = la.eig(M)
    rank = np.linalg.matrix_rank(M)
    nullity = M.shape[0] - rank
    return {'eigenvalues':[complex(x) for x in eigvals],'rank':int(rank),'nullity':int(nullity)}
