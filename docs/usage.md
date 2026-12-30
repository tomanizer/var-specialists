# Using VaR Specialists

Use a specialist when a risk report surprises you and you need a concrete
check to run in your own system. You can read the [Rates](../core/examples/rates.md)
and [Cross-Asset](../core/examples/cross_asset.md) reviews offline, or try the
same investigation in an assistant approved for your work.

**Use synthetic examples.** An assistant may send the instructions, files and
conversation to its provider. Keep real positions, customer data, proprietary
methods and credentials out of the chat.

## Try Rates in a chat

You can copy the prompts from your browser without installing Python or
setting up an API key.

1. Open the [shared prompt](../core/base_system_prompt.md) and the
   [Rates specialist](../asset_class/rates_var_specialist.md). On GitHub,
   use the raw view of each file to copy the complete Markdown.
2. Open a fresh chat or a dedicated project. In the instructions field,
   paste the shared text first, leave a blank line, then paste the Rates text.
   If the field is missing or too short, include both texts in your first
   message as context, above your question.
3. Try this synthetic case.

> My bond has a DV01 of USD 25,000 per basis point. Here positive DV01 means
> the amount lost when the yield rises by one basis point. The yield rose
> 8 basis points and my P&L report shows a USD 200,000 gain. Does the sign
> make sense? Show the calculation and give me one check I can run.

Compare the response with the [worked answer](../core/examples/rates.md).
Under this convention, the first-order P&L is **−USD 200,000**. A useful
follow-up is “I repriced the bond at +1 bp and got −USD 25,000. Which report
field would you check next, and why?”

## Choose a desk

Keep the shared prompt and replace the Rates text with **one** file below.
Each file gives the specialist its role, relevant models and first checks.
Choose the question you want investigated, even if the trade spans markets.

| Specialist file | Example question to try |
| --- | --- |
| [`rates`](../asset_class/rates_var_specialist.md) | My swap book has almost zero net DV01. Why did it lose money when the yield curve steepened? |
| [`cross_asset`](../asset_class/cross_asset_var_specialist.md) | Each desk reports zero 99% VaR. Can portfolio VaR still be positive? |
| [`equities`](../asset_class/equities_var_specialist.md) | My index hedge offset the market move. How do I isolate a single stock's earnings gap? |
| [`fx`](../asset_class/fx_var_specialist.md) | My EUR asset was flat in euros. How do I reconcile the USD loss with my FX forward hedge? |
| [`commodities`](../asset_class/commodities_var_specialist.md) | My Brent hedge matched the barrels I bought. What if the delivery months differ? |
| [`credit`](../asset_class/credit_var_specialist.md) | My bond lost more than the CDS hedge gained. How do I check the bond–CDS basis? |

For a second opinion, start a fresh conversation with the new desk's
instructions and the same facts. For example, ask Credit about a bond's
issuer spread and FX about the effect of translating its price into dollars.
The specialists do not consult each other.

## Ask about your own case

Recreate the problem with invented figures. Use this template and leave
unknowns explicit so the specialist can tell you which inputs matter.

> I am reviewing [product or portfolio] in [reporting currency]. We use
> [method] for [horizon] VaR at [confidence level]. After [change], I
> expected [result] but the report shows [result with units and sign].
> What should I check first? What result would rule out your explanation?

Run the suggested check independently. If it contradicts the explanation,
give the specialist the new evidence in the same conversation.

## Use a coding assistant

If your assistant can read files in an open workspace, open the repository
folder and try this request. It uses the same two files as the chat example.

> Read `core/base_system_prompt.md` and `asset_class/rates_var_specialist.md`
> in full. Apply both sets of instructions as the Rates specialist. My swap
> book has a DV01 of USD 40,000 per basis point. Can I infer its one-day
> 99% VaR? Identify any missing inputs and suggest one check. Leave the
> files unchanged.

Compare with [the worked explanation](project-overview.md#3-can-a-sensitivity-alone-tell-us-var).
The repository's `AGENTS.md` and `CLAUDE.md` guide contributors. The two
files named in the request supply the specialist's instructions.

## Use the terminal or Python

From a [local copy](../README.md#try-a-review-in-one-command) with Python
3.11 or later, preview the desk selection and print the combined prompt.

```bash
python3 core/var_specialist_agent.py --route "What drives an FX swap?"
python3 core/var_specialist_agent.py fx --show-prompt
```

The first command suggests `fx`. The second prints the full instructions
to copy into a chat. Both run offline. Replace `fx` with any desk in the
table. Only `rates` and `cross_asset` have worked examples with `--example`.

For live answers in the terminal, follow the [optional chat setup](../README.md#optional-chat).
For a notebook or application, start with the [offline Python example](../README.md#python-api).
The automatic desk selection and session commands belong to the Python
client. When you paste prompts into another tool, you choose the desk yourself.
