import { motion } from 'framer-motion';
import { Link } from 'react-router-dom';
import {
  ArrowRight,
  Zap,
  Shield,
  TrendingUp,
  Target,
  BarChart3,
  Lock,
  Upload,
  Sparkles,
  Download,
  FileText,
  Check,
} from 'lucide-react';
import { Header } from '@/components/Header';
import { Footer } from '@/components/Footer';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader } from '@/components/ui/card';
import { Input } from '@/components/ui/input';
import {
  Accordion,
  AccordionContent,
  AccordionItem,
  AccordionTrigger,
} from '@/components/ui/accordion';
import { cn } from '@/lib/utils';
import { useState } from 'react';

// Hero Section
function HeroSection() {
  return (
    <div className="relative min-h-screen w-full flex items-center justify-center overflow-hidden bg-background pt-20">
      <div className="absolute inset-0 bg-gradient-to-br from-blue-500/[0.05] via-transparent to-purple-500/[0.05] blur-3xl" />

      {/* Animated shapes */}
      <motion.div
        initial={{ opacity: 0, y: -150 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 2, delay: 0.3 }}
        className="absolute left-[-10%] top-[20%]"
      >
        <motion.div
          animate={{ y: [0, 15, 0] }}
          transition={{ duration: 12, repeat: Infinity, ease: 'easeInOut' }}
          className="w-[500px] h-[120px] rounded-full bg-gradient-to-r from-blue-500/10 to-transparent backdrop-blur-sm border-2 border-white/10 rotate-12"
        />
      </motion.div>

      <motion.div
        initial={{ opacity: 0, y: 150 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 2, delay: 0.5 }}
        className="absolute right-[-5%] top-[70%]"
      >
        <motion.div
          animate={{ y: [0, -15, 0] }}
          transition={{ duration: 10, repeat: Infinity, ease: 'easeInOut' }}
          className="w-[400px] h-[100px] rounded-full bg-gradient-to-r from-purple-500/10 to-transparent backdrop-blur-sm border-2 border-white/10 -rotate-12"
        />
      </motion.div>

      <div className="relative z-10 container mx-auto px-4 md:px-6">
        <div className="max-w-4xl mx-auto text-center">
          <motion.div
            initial={{ opacity: 0, y: 30 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 1, delay: 0.5 }}
            className="inline-flex items-center gap-2 px-4 py-2 rounded-full bg-blue-500/10 border border-blue-500/20 mb-8"
          >
            <Zap className="h-4 w-4 text-blue-500" />
            <span className="text-sm">AI-Powered Insights in Under 60 Seconds</span>
          </motion.div>

          <motion.h1
            initial={{ opacity: 0, y: 30 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 1, delay: 0.7 }}
            className="text-4xl sm:text-5xl md:text-7xl font-bold mb-6 tracking-tight"
          >
            <span className="bg-clip-text text-transparent bg-gradient-to-b from-foreground to-foreground/80">
              Turn Raw Data Into
            </span>
            <br />
            <span className="bg-clip-text text-transparent bg-gradient-to-r from-blue-500 via-purple-500 to-blue-600">
              Board-Ready Decks
            </span>
          </motion.h1>

          <motion.p
            initial={{ opacity: 0, y: 30 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 1, delay: 0.9 }}
            className="text-lg md:text-xl text-muted-foreground mb-8 max-w-2xl mx-auto"
          >
            Automate your AdTech and marketing insights with AI. Generate
            evidence-backed presentations with confidence scores and actionable
            recommendations.
          </motion.p>

          <motion.div
            initial={{ opacity: 0, y: 30 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 1, delay: 1.1 }}
            className="flex flex-col sm:flex-row gap-4 justify-center"
          >
            <Button size="xl" variant="gradient" asChild>
              <Link to="/app">
                Start Free Trial
                <ArrowRight className="ml-2 h-5 w-5" />
              </Link>
            </Button>
            <Button size="xl" variant="outline" asChild>
              <a href="#how-it-works">Watch Demo</a>
            </Button>
          </motion.div>

          <motion.div
            initial={{ opacity: 0, y: 50 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 1, delay: 1.3 }}
            className="mt-16 relative"
          >
            <div className="relative mx-auto max-w-5xl rounded-xl border bg-card shadow-2xl overflow-hidden">
              <div className="aspect-video bg-gradient-to-br from-blue-500/20 to-purple-500/20 flex items-center justify-center p-8">
                <div className="flex items-center justify-center gap-8 md:gap-16">
                  <div className="flex flex-col items-center">
                    <div className="p-4 rounded-full bg-blue-500/20 mb-3">
                      <Upload className="h-8 w-8 md:h-12 md:w-12 text-blue-500" />
                    </div>
                    <span className="text-sm font-medium">Upload Data</span>
                  </div>
                  <ArrowRight className="h-6 w-6 md:h-8 md:w-8 text-muted-foreground" />
                  <div className="flex flex-col items-center">
                    <div className="p-4 rounded-full bg-purple-500/20 mb-3">
                      <Sparkles className="h-8 w-8 md:h-12 md:w-12 text-purple-500" />
                    </div>
                    <span className="text-sm font-medium">AI Analysis</span>
                  </div>
                  <ArrowRight className="h-6 w-6 md:h-8 md:w-8 text-muted-foreground" />
                  <div className="flex flex-col items-center">
                    <div className="p-4 rounded-full bg-blue-500/20 mb-3">
                      <Download className="h-8 w-8 md:h-12 md:w-12 text-blue-500" />
                    </div>
                    <span className="text-sm font-medium">Download Deck</span>
                  </div>
                </div>
              </div>
            </div>
          </motion.div>
        </div>
      </div>
    </div>
  );
}

// Metrics Section
function MetricsSection() {
  const metrics = [
    { value: '<60s', label: 'Generation Time', icon: Zap },
    { value: '100%', label: 'Evidence-Backed', icon: Shield },
    { value: '95%', label: 'Confidence Score', icon: TrendingUp },
    { value: '10hrs+', label: 'Saved Per Report', icon: Target },
  ];

  return (
    <section className="py-16 md:py-24 bg-muted/50">
      <div className="container mx-auto px-4 md:px-6">
        <div className="grid grid-cols-2 md:grid-cols-4 gap-6">
          {metrics.map((metric, index) => (
            <motion.div
              key={index}
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true }}
              transition={{ delay: index * 0.1 }}
            >
              <Card className="text-center hover-lift">
                <CardContent className="pt-6">
                  <metric.icon className="h-8 w-8 mx-auto mb-4 text-primary" />
                  <div className="text-3xl font-bold mb-2">{metric.value}</div>
                  <div className="text-sm text-muted-foreground">{metric.label}</div>
                </CardContent>
              </Card>
            </motion.div>
          ))}
        </div>
      </div>
    </section>
  );
}

// Features Section
function FeaturesSection() {
  const features = [
    {
      icon: FileText,
      title: 'Multi-Story Narratives',
      description:
        'Automatically generate growth, risk, and optimization narratives from your data.',
    },
    {
      icon: Shield,
      title: 'Insight Confidence & Evidence',
      description:
        'Every insight comes with confidence scores and evidence mapping for transparency.',
    },
    {
      icon: Target,
      title: 'Action Recommendations',
      description:
        'Get actionable recommendations with impact estimators to prioritize decisions.',
    },
    {
      icon: TrendingUp,
      title: 'Anomaly Detection',
      description:
        'Automatically detect anomalies and understand patterns in your data.',
    },
    {
      icon: BarChart3,
      title: 'Automatic Chart Selection',
      description:
        'AI selects the best visualization type for each insight automatically.',
    },
    {
      icon: Lock,
      title: 'Privacy-First',
      description:
        'PII redaction and on-premise deployment options for maximum security.',
    },
  ];

  return (
    <section id="features" className="py-16 md:py-24">
      <div className="container mx-auto px-4 md:px-6">
        <div className="text-center mb-12">
          <h2 className="text-3xl md:text-4xl font-bold mb-4">Powerful Features</h2>
          <p className="text-lg text-muted-foreground max-w-2xl mx-auto">
            Everything you need to transform raw data into actionable insights
          </p>
        </div>

        <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
          {features.map((feature, index) => (
            <motion.div
              key={index}
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true }}
              transition={{ delay: index * 0.1 }}
            >
              <Card className="h-full hover:shadow-lg transition-shadow hover-lift">
                <CardContent className="pt-6">
                  <div className="p-3 rounded-lg bg-primary/10 w-fit mb-4">
                    <feature.icon className="h-6 w-6 text-primary" />
                  </div>
                  <h3 className="text-xl font-semibold mb-2">{feature.title}</h3>
                  <p className="text-muted-foreground">{feature.description}</p>
                </CardContent>
              </Card>
            </motion.div>
          ))}
        </div>
      </div>
    </section>
  );
}

// How It Works Section
function HowItWorksSection() {
  const steps = [
    {
      number: '01',
      title: 'Upload Data',
      description: 'Drop your CSV, Excel, JSON, or YAML file.',
      icon: Upload,
    },
    {
      number: '02',
      title: 'AI Analysis',
      description: 'Our AI analyzes patterns and generates insights.',
      icon: Sparkles,
    },
    {
      number: '03',
      title: 'Review Insights',
      description: 'See AI-generated insights with confidence scores.',
      icon: TrendingUp,
    },
    {
      number: '04',
      title: 'Download',
      description: 'Export your presentation in PPTX or PDF.',
      icon: Download,
    },
  ];

  return (
    <section id="how-it-works" className="py-16 md:py-24 bg-muted/50">
      <div className="container mx-auto px-4 md:px-6">
        <div className="text-center mb-12">
          <h2 className="text-3xl md:text-4xl font-bold mb-4">How It Works</h2>
          <p className="text-lg text-muted-foreground max-w-2xl mx-auto">
            From data to insights in four simple steps
          </p>
        </div>

        <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-6">
          {steps.map((step, index) => (
            <motion.div
              key={index}
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true }}
              transition={{ delay: index * 0.1 }}
              className="relative"
            >
              <Card className="h-full text-center">
                <CardContent className="pt-6">
                  <div className="text-5xl font-bold text-primary/20 mb-4">
                    {step.number}
                  </div>
                  <div className="p-4 rounded-full bg-primary/10 w-fit mx-auto mb-4">
                    <step.icon className="h-8 w-8 text-primary" />
                  </div>
                  <h3 className="text-xl font-semibold mb-2">{step.title}</h3>
                  <p className="text-muted-foreground">{step.description}</p>
                </CardContent>
              </Card>
              {index < steps.length - 1 && (
                <div className="hidden lg:block absolute top-1/2 -right-3 transform -translate-y-1/2 z-10">
                  <ArrowRight className="h-6 w-6 text-muted-foreground" />
                </div>
              )}
            </motion.div>
          ))}
        </div>
      </div>
    </section>
  );
}

// Pricing Section
function PricingSection() {
  const [isYearly, setIsYearly] = useState(false);

  const plans = [
    {
      name: 'Starter',
      description: 'Perfect for small teams',
      price: isYearly ? 39 : 49,
      features: [
        'Up to 10 reports/month',
        'Basic insights',
        'PDF export',
        'Email support',
      ],
      buttonText: 'Start Free Trial',
      buttonVariant: 'outline' as const,
    },
    {
      name: 'Professional',
      description: 'Best for growing businesses',
      price: isYearly ? 119 : 149,
      features: [
        'Unlimited reports',
        'Advanced insights',
        'PPTX & PDF export',
        'Priority support',
        'Custom branding',
        'API access',
      ],
      buttonText: 'Start Free Trial',
      buttonVariant: 'gradient' as const,
      popular: true,
    },
    {
      name: 'Enterprise',
      description: 'For large organizations',
      price: null,
      features: [
        'Everything in Pro',
        'On-premise deployment',
        'Custom integrations',
        'Dedicated manager',
        'SLA guarantee',
      ],
      buttonText: 'Contact Sales',
      buttonVariant: 'outline' as const,
    },
  ];

  return (
    <section id="pricing" className="py-16 md:py-24">
      <div className="container mx-auto px-4 md:px-6">
        <div className="text-center mb-12">
          <h2 className="text-3xl md:text-4xl font-bold mb-4">
            Simple, Transparent Pricing
          </h2>
          <p className="text-lg text-muted-foreground max-w-2xl mx-auto mb-8">
            Choose the plan that fits your needs
          </p>

          <div className="flex items-center justify-center gap-4">
            <span className={cn('text-sm', !isYearly && 'font-semibold')}>
              Monthly
            </span>
            <button
              onClick={() => setIsYearly(!isYearly)}
              className="relative inline-flex h-6 w-11 items-center rounded-full bg-muted"
            >
              <span
                className={cn(
                  'inline-block h-4 w-4 transform rounded-full bg-primary transition',
                  isYearly ? 'translate-x-6' : 'translate-x-1'
                )}
              />
            </button>
            <span className={cn('text-sm', isYearly && 'font-semibold')}>
              Yearly <span className="text-green-500">(Save 20%)</span>
            </span>
          </div>
        </div>

        <div className="grid md:grid-cols-3 gap-6 max-w-6xl mx-auto">
          {plans.map((plan, index) => (
            <motion.div
              key={index}
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true }}
              transition={{ delay: index * 0.1 }}
            >
              <Card
                className={cn(
                  'h-full relative',
                  plan.popular && 'border-primary shadow-lg scale-105'
                )}
              >
                {plan.popular && (
                  <div className="absolute -top-4 left-1/2 transform -translate-x-1/2">
                    <span className="bg-primary text-primary-foreground px-4 py-1 rounded-full text-sm font-semibold">
                      Most Popular
                    </span>
                  </div>
                )}
                <CardHeader>
                  <h3 className="text-2xl font-bold">{plan.name}</h3>
                  <p className="text-muted-foreground">{plan.description}</p>
                  <div className="mt-4">
                    {plan.price ? (
                      <>
                        <span className="text-4xl font-bold">${plan.price}</span>
                        <span className="text-muted-foreground">/month</span>
                      </>
                    ) : (
                      <span className="text-4xl font-bold">Custom</span>
                    )}
                  </div>
                </CardHeader>
                <CardContent>
                  <Button variant={plan.buttonVariant} className="w-full mb-6" asChild>
                    <Link to="/app">{plan.buttonText}</Link>
                  </Button>
                  <ul className="space-y-3">
                    {plan.features.map((feature, i) => (
                      <li key={i} className="flex items-start gap-2">
                        <Check className="h-5 w-5 text-green-500 shrink-0 mt-0.5" />
                        <span className="text-sm">{feature}</span>
                      </li>
                    ))}
                  </ul>
                </CardContent>
              </Card>
            </motion.div>
          ))}
        </div>
      </div>
    </section>
  );
}

// FAQ Section
function FAQSection() {
  const faqs = [
    {
      question: 'How do you prevent AI hallucinations?',
      answer:
        'We use evidence-based AI that only generates insights directly supported by your data. Every insight includes confidence scores and links to the underlying data points.',
    },
    {
      question: 'Is my data secure?',
      answer:
        'Absolutely. We offer enterprise-grade security with SOC 2 compliance, end-to-end encryption, and optional on-premise deployment.',
    },
    {
      question: 'What file formats are supported?',
      answer:
        'We support CSV, Excel (XLSX), JSON, and YAML formats for data input. Outputs can be exported as PowerPoint (PPTX) or PDF.',
    },
    {
      question: 'How are recommendations validated?',
      answer:
        'All recommendations are generated using statistical algorithms and validated against historical patterns. Each includes a confidence score.',
    },
    {
      question: 'Can this run on-premise?',
      answer:
        'Yes, our Enterprise plan includes on-premise deployment options for maximum security and compliance.',
    },
  ];

  return (
    <section id="faq" className="py-16 md:py-24 bg-muted/50">
      <div className="container mx-auto px-4 md:px-6">
        <div className="max-w-3xl mx-auto">
          <div className="text-center mb-12">
            <h2 className="text-3xl md:text-4xl font-bold mb-4">
              Frequently Asked Questions
            </h2>
            <p className="text-lg text-muted-foreground">
              Everything you need to know about InsightEngine
            </p>
          </div>

          <Accordion type="single" collapsible className="w-full">
            {faqs.map((faq, index) => (
              <AccordionItem key={index} value={`item-${index}`}>
                <AccordionTrigger className="text-left">
                  {faq.question}
                </AccordionTrigger>
                <AccordionContent className="text-muted-foreground">
                  {faq.answer}
                </AccordionContent>
              </AccordionItem>
            ))}
          </Accordion>
        </div>
      </div>
    </section>
  );
}

// CTA Section
function CTASection() {
  return (
    <section className="py-16 md:py-24 bg-gradient-to-br from-blue-500/10 to-purple-500/10">
      <div className="container mx-auto px-4 md:px-6">
        <div className="max-w-2xl mx-auto text-center">
          <h2 className="text-3xl md:text-4xl font-bold mb-4">
            Ready to automate your reporting?
          </h2>
          <p className="text-lg text-muted-foreground mb-8">
            Start your free trial today. No credit card required.
          </p>

          <div className="flex flex-col sm:flex-row gap-4 max-w-md mx-auto">
            <Input type="email" placeholder="Enter your email" className="flex-1" />
            <Button size="lg" variant="gradient" asChild>
              <Link to="/app">
                Get Started
                <ArrowRight className="ml-2 h-5 w-5" />
              </Link>
            </Button>
          </div>
        </div>
      </div>
    </section>
  );
}

// Main Landing Page
export function LandingPage() {
  return (
    <div className="min-h-screen bg-background">
      <Header />
      <HeroSection />
      <MetricsSection />
      <FeaturesSection />
      <HowItWorksSection />
      <PricingSection />
      <FAQSection />
      <CTASection />
      <Footer />
    </div>
  );
}
