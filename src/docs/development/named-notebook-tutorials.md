# Named Notebook Kernels for Lexos Tutorials

To run the tutorial notebooks from a virtual environment that contains the `lexos` library without changing the `lexos-docs` interpreter for other scripts, you can register a named Jupyter kernel. Here are the steps.

## Activate the Lexos Environment

1. Clone the `lexos` repo if you have not already done so.
2. Navigate to the `lexos` project folder.
3. If you are **not** using `uv`, you will need to activate the environment with one of the following methods:

- Linux / macOS / WSL:

  ```bash
  source .venv/bin/activate
  ```

- Windows CMD:

  ```cmd
  .venv\Scripts\activate.bat
  ```

- Windows PowerShell:

  ```powershell
  .venv\Scripts\Activate.ps1
  ```

## Register a Named Kernel

Run the following command if you are using `uv`:

```bash
uv run python -m ipykernel install --user --name lexos-tutorial --display-name "Python (lexos tutorial)"
```

or, if you are not using `uv`:

```bash
python -m ipykernel install --user --name lexos-tutorial --display-name "Python (lexos tutorial)"
```

This creates a kernel spec named "Python (lexos tutorial)" for the interpreter in your virtual environment.

## Verify the Kernel

To verify that the kernel has been created, run `uv run jupyter kernelspec list` or `jupyter kernelspec list`.

You should see:

- `lexos-tutorial`
- or the display name `Python (lexos tutorial)`

## Select the Kernel in VS Code

Open a tutorial notebook in your `lexos-docs` project folder.

- Click `Select Kernel`
- Choose `Select Another Kernel...`
- Pick `Jupyter Kernel...`
- Select `Python (lexos tutorial)` (or your chosen display name)

If the kernel does not appear immediately:

- run `Developer: Reload Window`
- or restart the notebook server in VS Code

---

## Notes

- This kernel is for notebooks only.
- It does not change the interpreter used by regular Python scripts outside the `tutorials` folder.
- In WSL, make sure the kernel is installed inside WSL, not on Windows.
- If VS Code had a manual kernel entry from before, reloading the window usually lets the new named kernel appear.
